// MongoDB initialization script
db = db.getSiblingDB('summarizer_db');

// Create collections
db.createCollection('summaries');

// Create indexes for better performance
db.summaries.createIndex({ "timestamp": -1 });
db.summaries.createIndex({ "text_hash": 1 });
db.summaries.createIndex({ 
    "timestamp": -1, 
    "input_length": 1, 
    "summary_length": 1 
});

print('✅ Database initialized successfully!');