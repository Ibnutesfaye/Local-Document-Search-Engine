# 🔍 Local Document Search Engine

A complete, well-structured local document search engine built with FastAPI, implementing both TF-IDF and BM25 ranking algorithms with comprehensive evaluation metrics.

## 🎯 Project Overview

This search engine allows users to:
- Search through a local collection of text documents via a web interface
- Compare TF-IDF and BM25 ranking algorithms
- Evaluate search performance using standard IR metrics (Precision@k, Recall@k, F1-score)
- Access search functionality through RESTful APIs

## 🏗️ Project Structure

```
search_engine/
├── app.py                          # FastAPI web application
├── search.py                       # Search algorithms (TF-IDF, BM25)
├── preprocessing.py                # Text preprocessing pipeline
├── evaluation.py                   # IR evaluation metrics
├── data/                          # Document collection
│   ├── machine_learning_basics.txt
│   ├── python_programming_guide.txt
│   ├── data_science_overview.txt
│   ├── artificial_intelligence_intro.txt
│   ├── neural_networks_explained.txt
│   ├── web_development_basics.txt
│   ├── database_fundamentals.txt
│   └── software_engineering_principles.txt
├── templates/
│   └── index.html                 # Search interface template
├── static/
│   └── style.css                  # Responsive stylesheet
├── requirements.txt               # Python dependencies
├── test_system.py                 # System integration tests
├── test_api.py                    # API endpoint tests
└── README.md                      # This file
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9 or higher
- pip package manager

### Installation

1. **Clone or download the project**
```bash
# If you have the project files, navigate to the search_engine directory
cd search_engine
```

2. **Create a virtual environment (recommended)**
```bash
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Test the system**
```bash
python test_system.py
```

5. **Start the web server**
```bash
uvicorn app:app --reload
```

6. **Access the application**
   - Open your browser and go to: http://localhost:8000
   - Use the search interface to test both algorithms

## 🔧 Usage

### Web Interface
1. Enter your search query in the search box
2. Select algorithm (TF-IDF or BM25)
3. Choose number of results to display
4. Click "Search" to see ranked results

### API Endpoints

#### Search Documents
```bash
GET /search?query=machine learning&algorithm=tfidf&k=10
```

**Parameters:**
- `query` (required): Search query string
- `algorithm` (optional): "tfidf" or "bm25" (default: "tfidf")
- `k` (optional): Number of results (default: 10)

**Response:**
```json
{
  "query": "machine learning",
  "algorithm": "tfidf",
  "total_results": 5,
  "results": [
    {
      "document_name": "machine_learning_basics.txt",
      "score": 0.4616,
      "snippet": "Machine learning is a subset of artificial intelligence...",
      "file_path": "data/machine_learning_basics.txt"
    }
  ]
}
```

#### Evaluate Performance
```bash
GET /evaluate?queries=machine learning,python programming&algorithm=tfidf&k_values=1,3,5
```

#### Health Check
```bash
GET /health
```

#### System Information
```bash
GET /info
```

## 🧠 Algorithm Comparison

### TF-IDF (Term Frequency-Inverse Document Frequency)
- **How it works**: Measures term importance based on frequency in document vs. entire corpus
- **Strengths**: 
  - Good for keyword-based searches
  - Fast computation with sparse matrices
  - Well-established and interpretable
- **Best for**: Specific term matching, technical document search
- **Implementation**: Uses scikit-learn's TfidfVectorizer with cosine similarity

### BM25 (Best Matching 25)
- **How it works**: Probabilistic ranking function with document length normalization
- **Strengths**:
  - Handles document length variations better
  - More sophisticated term frequency handling
  - Better for natural language queries
- **Best for**: Natural language queries, varied document lengths
- **Implementation**: Uses rank-bm25 library with k1=1.2, b=0.75

### When to Use Which?
- **Use TF-IDF** for: Keyword searches, technical documents, when you need fast performance
- **Use BM25** for: Natural language queries, mixed document types, when document length varies significantly

## 📊 Text Preprocessing Pipeline

The system applies a comprehensive preprocessing pipeline:

1. **Lowercasing**: Convert all text to lowercase
2. **Punctuation Removal**: Remove punctuation marks
3. **Tokenization**: Split text into individual words
4. **Stopword Removal**: Remove common English words (the, and, is, etc.)
5. **Stemming**: Reduce words to their root form using Porter Stemmer

Example:
```
Input:  "This is a SAMPLE text with punctuation!"
Output: ['sampl', 'text', 'punctuat']
```

## 📈 Evaluation Metrics

The system implements standard Information Retrieval metrics:

- **Precision@k**: Fraction of retrieved documents that are relevant
- **Recall@k**: Fraction of relevant documents that are retrieved
- **F1-score@k**: Harmonic mean of precision and recall

## 🧪 Testing

### Run System Tests
```bash
python test_system.py
```

### Run API Tests
```bash
python test_api.py
```

### Sample Queries to Try
- "machine learning"
- "python programming"
- "data science"
- "artificial intelligence"
- "neural networks"
- "web development"

## 🛠️ Development

### Adding New Documents
1. Place `.txt` files in the `data/` directory
2. Restart the server to reindex documents

### Customizing Algorithms
- **TF-IDF parameters**: Modify `TfidfVectorizer` settings in `search.py`
- **BM25 parameters**: Adjust k1 and b values in `search.py`
- **Preprocessing**: Modify functions in `preprocessing.py`

### API Documentation
- Visit http://localhost:8000/docs for interactive API documentation
- Visit http://localhost:8000/redoc for alternative documentation

## 📋 Dependencies

- **FastAPI**: Modern web framework for building APIs
- **Uvicorn**: ASGI server for running FastAPI
- **scikit-learn**: Machine learning library (TF-IDF implementation)
- **rank-bm25**: BM25 algorithm implementation
- **NLTK**: Natural language processing toolkit
- **Jinja2**: Template engine for HTML rendering
- **NumPy**: Numerical computing library

## 🚀 Performance

- **Document Loading**: Handles 500-2000 documents efficiently
- **Search Speed**: Sub-second response times for typical queries
- **Memory Usage**: Optimized with sparse matrices for TF-IDF
- **Scalability**: Suitable for local document collections

## 🔍 Troubleshooting

### Common Issues

1. **NLTK Data Missing**
   ```bash
   python -c "import nltk; nltk.download('punkt'); nltk.download('punkt_tab'); nltk.download('stopwords')"
   ```

2. **No Documents Found**
   - Ensure `.txt` files are in the `data/` directory
   - Check file permissions and encoding

3. **Server Won't Start**
   - Check if port 8000 is available
   - Verify all dependencies are installed

4. **Search Returns No Results**
   - Try different queries
   - Check if documents contain relevant content
   - Verify preprocessing is working correctly

## 📝 Sample Output

### Search Results
```
Query: "machine learning"
Algorithm: TF-IDF
Results: 3 documents

1. machine_learning_basics.txt (score: 0.4616)
   Machine Learning Fundamentals. Machine learning is a subset of artificial intelligence...

2. artificial_intelligence_intro.txt (score: 0.1050)
   Introduction to Artificial Intelligence. AI technologies include Machine Learning...

3. data_science_overview.txt (score: 0.0915)
   Data Science Process includes Model Building: Applying statistical and machine learning...
```

### Evaluation Results
```
Query: 'machine learning'
  Precision@3: 0.667
  Recall@3: 1.000
  F1@3: 0.800
```

## 🤝 Contributing

This project follows clean code principles:
- Comprehensive documentation and comments
- Modular architecture with clear separation of concerns
- Extensive error handling and logging
- Unit and integration tests

## 📄 License

This project is for educational and research purposes. Feel free to use and modify as needed.

## 🎉 Acknowledgments

- Built with FastAPI for modern Python web development
- Uses scikit-learn for robust TF-IDF implementation
- Implements BM25 using the rank-bm25 library
- NLTK for comprehensive text preprocessing
- Responsive design with modern CSS

---

**Ready to search!** 🚀 Start the server with `uvicorn app:app --reload` and visit http://localhost:8000
