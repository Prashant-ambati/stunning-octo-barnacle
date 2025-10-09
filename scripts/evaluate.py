#!/usr/bin/env python3
"""
Evaluation script for the summarization model using ROUGE metrics
"""

import asyncio
import json
import time
from typing import List, Dict
from rouge_score import rouge_scorer
import pandas as pd
from datasets import load_dataset
import argparse

from app.models.summarizer import SummarizerModel
from app.core.config import settings

class SummarizationEvaluator:
    def __init__(self):
        self.scorer = rouge_scorer.RougeScorer(['rouge1', 'rouge2', 'rougeL'], use_stemmer=True)
        self.model = None
        
    async def load_model(self):
        """Load the summarization model"""
        self.model = SummarizerModel()
        await self.model.load_model()
        
    def calculate_rouge_scores(self, predictions: List[str], references: List[str]) -> Dict:
        """Calculate ROUGE scores for predictions vs references"""
        rouge1_scores = []
        rouge2_scores = []
        rougeL_scores = []
        
        for pred, ref in zip(predictions, references):
            scores = self.scorer.score(ref, pred)
            rouge1_scores.append(scores['rouge1'].fmeasure)
            rouge2_scores.append(scores['rouge2'].fmeasure)
            rougeL_scores.append(scores['rougeL'].fmeasure)
        
        return {
            'rouge1': {
                'mean': sum(rouge1_scores) / len(rouge1_scores),
                'scores': rouge1_scores
            },
            'rouge2': {
                'mean': sum(rouge2_scores) / len(rouge2_scores),
                'scores': rouge2_scores
            },
            'rougeL': {
                'mean': sum(rougeL_scores) / len(rougeL_scores),
                'scores': rougeL_scores
            }
        }
    
    async def evaluate_on_dataset(self, dataset_name: str = "cnn_dailymail", num_samples: int = 100):
        """Evaluate model on a standard dataset"""
        print(f"📊 Evaluating on {dataset_name} dataset ({num_samples} samples)...")
        
        # Load dataset
        if dataset_name == "cnn_dailymail":
            dataset = load_dataset("cnn_dailymail", "3.0.0", split="test")
        else:
            raise ValueError(f"Dataset {dataset_name} not supported")
        
        # Sample data
        sample_data = dataset.shuffle(seed=42).select(range(num_samples))
        
        # Generate summaries
        predictions = []
        references = []
        inference_times = []
        
        print("🔄 Generating summaries...")
        for i, example in enumerate(sample_data):
            if i % 10 == 0:
                print(f"Progress: {i}/{num_samples}")
            
            # Generate summary
            start_time = time.time()
            result = await self.model.summarize(
                text=example['article'],
                max_length=150,
                min_length=50
            )
            inference_time = time.time() - start_time
            
            predictions.append(result['summary'])
            references.append(example['highlights'])
            inference_times.append(inference_time)
        
        # Calculate ROUGE scores
        print("📈 Calculating ROUGE scores...")
        rouge_scores = self.calculate_rouge_scores(predictions, references)
        
        # Calculate performance metrics
        avg_inference_time = sum(inference_times) / len(inference_times)
        total_time = sum(inference_times)
        
        # Prepare results
        results = {
            'dataset': dataset_name,
            'num_samples': num_samples,
            'rouge_scores': rouge_scores,
            'performance': {
                'avg_inference_time': avg_inference_time,
                'total_time': total_time,
                'throughput': num_samples / total_time
            },
            'model_info': self.model.get_model_info()
        }
        
        return results
    
    def save_results(self, results: Dict, output_file: str = "evaluation_results.json"):
        """Save evaluation results to file"""
        with open(output_file, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        print(f"💾 Results saved to {output_file}")
    
    def print_results(self, results: Dict):
        """Print evaluation results in a formatted way"""
        print("\n" + "="*50)
        print("📊 EVALUATION RESULTS")
        print("="*50)
        
        print(f"Dataset: {results['dataset']}")
        print(f"Samples: {results['num_samples']}")
        print(f"Model: {results['model_info']['model_name']}")
        print(f"Model Type: {results['model_info']['model_type']}")
        
        print("\n🎯 ROUGE Scores:")
        for metric, scores in results['rouge_scores'].items():
            print(f"  {metric.upper()}: {scores['mean']:.4f}")
        
        print("\n⚡ Performance:")
        perf = results['performance']
        print(f"  Avg Inference Time: {perf['avg_inference_time']:.3f}s")
        print(f"  Total Time: {perf['total_time']:.2f}s")
        print(f"  Throughput: {perf['throughput']:.2f} summaries/sec")
        
        print("="*50)

async def main():
    parser = argparse.ArgumentParser(description="Evaluate summarization model")
    parser.add_argument("--dataset", default="cnn_dailymail", help="Dataset to evaluate on")
    parser.add_argument("--samples", type=int, default=100, help="Number of samples to evaluate")
    parser.add_argument("--output", default="evaluation_results.json", help="Output file for results")
    
    args = parser.parse_args()
    
    # Initialize evaluator
    evaluator = SummarizationEvaluator()
    
    # Load model
    print("🚀 Loading model...")
    await evaluator.load_model()
    
    # Run evaluation
    results = await evaluator.evaluate_on_dataset(
        dataset_name=args.dataset,
        num_samples=args.samples
    )
    
    # Print and save results
    evaluator.print_results(results)
    evaluator.save_results(results, args.output)

if __name__ == "__main__":
    asyncio.run(main())