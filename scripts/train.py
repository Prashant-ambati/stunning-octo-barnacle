#!/usr/bin/env python3
"""
Fine-tuning script for BART model on custom datasets
"""

import torch
from transformers import (
    BartTokenizer, BartForConditionalGeneration,
    TrainingArguments, Trainer, DataCollatorForSeq2Seq
)
from datasets import load_dataset, Dataset
import pandas as pd
import argparse
import os
from typing import Dict, List
import json

class SummarizationTrainer:
    def __init__(self, model_name: str = "facebook/bart-large-cnn"):
        self.model_name = model_name
        self.tokenizer = None
        self.model = None
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        
    def load_model_and_tokenizer(self):
        """Load BART model and tokenizer"""
        print(f"🔄 Loading {self.model_name}...")
        
        self.tokenizer = BartTokenizer.from_pretrained(self.model_name)
        self.model = BartForConditionalGeneration.from_pretrained(self.model_name)
        
        print(f"✅ Model loaded on {self.device}")
        
    def prepare_dataset(self, dataset_name: str = "cnn_dailymail", num_samples: int = 1000):
        """Prepare dataset for training"""
        print(f"📊 Loading {dataset_name} dataset...")
        
        if dataset_name == "cnn_dailymail":
            dataset = load_dataset("cnn_dailymail", "3.0.0")
            
            # Sample data for faster training
            train_data = dataset["train"].shuffle(seed=42).select(range(num_samples))
            val_data = dataset["validation"].shuffle(seed=42).select(range(num_samples // 10))
            
            # Prepare data
            train_texts = [example["article"] for example in train_data]
            train_summaries = [example["highlights"] for example in train_data]
            
            val_texts = [example["article"] for example in val_data]
            val_summaries = [example["highlights"] for example in val_data]
            
        elif dataset_name == "arxiv":
            # Load arXiv dataset (you would need to implement this)
            raise NotImplementedError("arXiv dataset loading not implemented")
        else:
            raise ValueError(f"Dataset {dataset_name} not supported")
        
        # Tokenize data
        print("🔄 Tokenizing data...")
        train_dataset = self.tokenize_data(train_texts, train_summaries)
        val_dataset = self.tokenize_data(val_texts, val_summaries)
        
        return train_dataset, val_dataset
    
    def tokenize_data(self, texts: List[str], summaries: List[str]) -> Dataset:
        """Tokenize texts and summaries"""
        def tokenize_function(examples):
            # Tokenize inputs
            model_inputs = self.tokenizer(
                examples["text"],
                max_length=1024,
                truncation=True,
                padding=True
            )
            
            # Tokenize targets
            with self.tokenizer.as_target_tokenizer():
                labels = self.tokenizer(
                    examples["summary"],
                    max_length=150,
                    truncation=True,
                    padding=True
                )
            
            model_inputs["labels"] = labels["input_ids"]
            return model_inputs
        
        # Create dataset
        dataset = Dataset.from_dict({
            "text": texts,
            "summary": summaries
        })
        
        # Apply tokenization
        tokenized_dataset = dataset.map(
            tokenize_function,
            batched=True,
            remove_columns=dataset.column_names
        )
        
        return tokenized_dataset
    
    def train(
        self,
        train_dataset: Dataset,
        val_dataset: Dataset,
        output_dir: str = "./models/fine-tuned-bart",
        num_epochs: int = 3,
        batch_size: int = 4,
        learning_rate: float = 5e-5
    ):
        """Fine-tune the model"""
        print("🚀 Starting training...")
        
        # Training arguments
        training_args = TrainingArguments(
            output_dir=output_dir,
            num_train_epochs=num_epochs,
            per_device_train_batch_size=batch_size,
            per_device_eval_batch_size=batch_size,
            warmup_steps=500,
            weight_decay=0.01,
            logging_dir=f"{output_dir}/logs",
            logging_steps=100,
            evaluation_strategy="steps",
            eval_steps=500,
            save_steps=1000,
            save_total_limit=2,
            load_best_model_at_end=True,
            metric_for_best_model="eval_loss",
            greater_is_better=False,
            learning_rate=learning_rate,
            fp16=torch.cuda.is_available(),  # Use mixed precision if GPU available
            dataloader_pin_memory=False,
            remove_unused_columns=False
        )
        
        # Data collator
        data_collator = DataCollatorForSeq2Seq(
            tokenizer=self.tokenizer,
            model=self.model,
            padding=True
        )
        
        # Initialize trainer
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=train_dataset,
            eval_dataset=val_dataset,
            tokenizer=self.tokenizer,
            data_collator=data_collator
        )
        
        # Train
        trainer.train()
        
        # Save model
        trainer.save_model()
        self.tokenizer.save_pretrained(output_dir)
        
        print(f"✅ Training completed! Model saved to {output_dir}")
        
        return trainer
    
    def save_training_config(self, output_dir: str, config: Dict):
        """Save training configuration"""
        config_path = os.path.join(output_dir, "training_config.json")
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        print(f"💾 Training config saved to {config_path}")

def main():
    parser = argparse.ArgumentParser(description="Fine-tune BART for summarization")
    parser.add_argument("--model", default="facebook/bart-large-cnn", help="Base model to fine-tune")
    parser.add_argument("--dataset", default="cnn_dailymail", help="Dataset to train on")
    parser.add_argument("--samples", type=int, default=1000, help="Number of training samples")
    parser.add_argument("--epochs", type=int, default=3, help="Number of training epochs")
    parser.add_argument("--batch-size", type=int, default=4, help="Training batch size")
    parser.add_argument("--learning-rate", type=float, default=5e-5, help="Learning rate")
    parser.add_argument("--output-dir", default="./models/fine-tuned-bart", help="Output directory")
    
    args = parser.parse_args()
    
    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Initialize trainer
    trainer = SummarizationTrainer(model_name=args.model)
    
    # Load model and tokenizer
    trainer.load_model_and_tokenizer()
    
    # Prepare dataset
    train_dataset, val_dataset = trainer.prepare_dataset(
        dataset_name=args.dataset,
        num_samples=args.samples
    )
    
    # Train model
    training_result = trainer.train(
        train_dataset=train_dataset,
        val_dataset=val_dataset,
        output_dir=args.output_dir,
        num_epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.learning_rate
    )
    
    # Save training configuration
    config = {
        "base_model": args.model,
        "dataset": args.dataset,
        "num_samples": args.samples,
        "num_epochs": args.epochs,
        "batch_size": args.batch_size,
        "learning_rate": args.learning_rate,
        "final_train_loss": training_result.log_history[-1].get("train_loss", "N/A"),
        "final_eval_loss": training_result.log_history[-1].get("eval_loss", "N/A")
    }
    
    trainer.save_training_config(args.output_dir, config)
    
    print("🎉 Training pipeline completed successfully!")

if __name__ == "__main__":
    main()