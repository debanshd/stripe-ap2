# LangSmith Evaluation Plan for AP2 + Stripe Integration

This document outlines the comprehensive evaluation strategy using LangSmith for testing and monitoring the AP2 shopping agent system.

## **Overview**

The evaluation plan provides systematic testing and monitoring capabilities to ensure the AP2 shopping agent performs reliably in production. This includes dataset management, performance evaluation, and continuous monitoring.

## **Project Structure Addition**

Add these files to your existing project:

```
stripe-ap2/
├── src/merchant_agent/
│   ├── dataset_manager.py
│   └── ... (existing backend files)
├── scripts/
│   └── test_dataset.py
├── data/
│   └── test_queries.json
└── ... (existing project files)
```

## **Dependencies**

Update `pyproject.toml` to include LangSmith:

```toml
[project.optional-dependencies]
nlp = [
    "openai>=1.0.0",
    "langchain>=0.1.0",
    "langsmith>=0.1.0"
]
```

## **Environment Variables**

Add to `.env.example`:

```bash
# Required: For LangSmith dataset testing and evaluation
LANGSMITH_API_KEY=ls__your_api_key_here
LANGSMITH_PROJECT=stripe-ap2-shopping-demo
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
```

## **Test Dataset Structure**

### **1. Create Test Dataset:** `data/test_queries.json`

```json
{
    "test_queries": [
        {
            "query": "I need a comfortable red shirt for work",
            "expected_intent": {
                "categories": ["clothing"],
                "colors": ["red"],
                "style": "professional",
                "qualities": ["comfortable"]
            }
        },
        {
            "query": "Find me affordable blue jeans under $50",
            "expected_intent": {
                "categories": ["clothing"],
                "colors": ["blue"],
                "max_price_cents": 5000,
                "style": "casual"
            }
        },
        {
            "query": "Show me quality running shoes for my morning jog",
            "expected_intent": {
                "categories": ["shoes"],
                "qualities": ["quality", "running"],
                "style": "sporty"
            }
        },
        {
            "query": "I want something casual and comfortable for lounging",
            "expected_intent": {
                "style": "casual",
                "qualities": ["comfortable"]
            }
        },
        {
            "query": "Get me the best deal on professional clothing",
            "expected_intent": {
                "style": "professional",
                "product_preferences": {
                    "affordability": true
                }
            }
        }
    ]
}
```

## **LangSmith Dataset Manager**

### **2. Create `src/merchant_agent/dataset_manager.py`:**

```python
from langsmith import Client
from langsmith.schemas import Example
import json
import os
from typing import Dict, List, Any

class LangSmithDatasetManager:
    """Manage LangSmith datasets for AP2 shopping agent testing."""
    
    def __init__(self):
        self.client = Client(
            api_key=os.getenv("LANGSMITH_API_KEY"),
            api_url=os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")
        )
        self.dataset_name = "stripe-ap2-shopping-demo"
        self.project_name = os.getenv("LANGSMITH_PROJECT", "stripe-ap2-shopping-demo")
    
    def create_test_dataset(self) -> str:
        """Create a test dataset for shopping queries."""
        with open("data/test_queries.json", "r") as f:
            test_data = json.load(f)
        
        dataset = self.client.create_dataset(
            dataset_name=self.dataset_name,
            description="Test dataset for AP2 shopping agent demo - DevRel showcase"
        )
        
        for i, test_case in enumerate(test_data["test_queries"]):
            self.client.create_example(
                inputs={"query": test_case["query"]},
                outputs=test_case["expected_intent"],
                dataset_id=dataset.id
            )
            print(f"✅ Added test case {i+1}: {test_case['query'][:50]}...")
        
        print(f"🎯 Created dataset '{self.dataset_name}' with {len(test_data['test_queries'])} test cases")
        return dataset.id
    
    def run_evaluation(self, llm_chain) -> Dict[str, Any]:
        """Run evaluation on the test dataset."""
        print(f"🧪 Running evaluation on dataset: {self.dataset_name}")
        
        results = self.client.run_on_dataset(
            dataset_name=self.dataset_name,
            llm_or_chain_factory=llm_chain,
            evaluation=self.shopping_intent_evaluator,
            project_name=self.project_name
        )
        
        return results
    
    def shopping_intent_evaluator(self, run, example) -> Dict[str, Any]:
        """Evaluate shopping intent parsing accuracy."""
        predicted = run.outputs
        expected = example.outputs
        
        field_accuracy = {}
        total_accuracy = 0
        total_fields = 0
        
        for key, expected_value in expected.items():
            if key in predicted:
                if isinstance(expected_value, list):
                    accuracy = len(set(predicted[key]) & set(expected_value)) / len(set(expected_value)) if expected_value else 1.0
                else:
                    accuracy = 1.0 if predicted[key] == expected_value else 0.0
                
                field_accuracy[key] = accuracy
                total_accuracy += accuracy
                total_fields += 1
            else:
                field_accuracy[key] = 0.0
                total_fields += 1
        
        overall_accuracy = total_accuracy / total_fields if total_fields > 0 else 0.0
        
        return {
            "overall_accuracy": overall_accuracy,
            "field_accuracy": field_accuracy,
            "correct_fields": int(total_accuracy),
            "total_fields": total_fields,
            "query": example.inputs["query"]
        }
    
    def get_dataset_metrics(self) -> Dict[str, Any]:
        """Get comprehensive metrics for the dataset."""
        dataset = self.client.read_dataset(dataset_name=self.dataset_name)
        runs = list(self.client.list_runs(project_name=self.project_name))
        
        if not runs:
            return {"error": "No evaluation runs found"}
        
        # Calculate aggregate metrics
        total_runs = len(runs)
        successful_runs = len([r for r in runs if r.status == "success"])
        avg_accuracy = sum(r.feedback.get("overall_accuracy", 0) for r in runs if r.feedback) / total_runs if total_runs > 0 else 0
        
        return {
            "dataset_name": self.dataset_name,
            "total_test_cases": dataset.num_examples,
            "total_runs": total_runs,
            "successful_runs": successful_runs,
            "success_rate": successful_runs / total_runs if total_runs > 0 else 0,
            "average_accuracy": avg_accuracy,
            "project_url": f"https://smith.langchain.com/projects/{self.project_name}"
        }
```

## **Enhanced Shopping Agent with LangSmith**

### **3. Update `scripts/shopping_agent.py`:**

```python
# Add to existing shopping_agent.py
from langsmith import Client
from langsmith.wrappers import wrap_openai
from src.merchant_agent.dataset_manager import LangSmithDatasetManager

class LangSmithShoppingAgent(LLMShoppingAgent):
    """Shopping agent with LangSmith integration for testing and evaluation."""
    
    def __init__(self, merchant_api_url: str = None):
        super().__init__(merchant_api_url)
        self.langsmith_client = Client(
            api_key=os.getenv("LANGSMITH_API_KEY"),
            api_url=os.getenv("LANGSMITH_ENDPOINT", "https://api.smith.langchain.com")
        )
        # Wrap OpenAI client for automatic tracing
        self.nlp.client = wrap_openai(self.nlp.client)
    
    async def parse_shopping_intent(self, query: str) -> Dict[str, Any]:
        """Parse shopping intent with LangSmith tracing."""
        # This will be automatically traced by LangSmith
        return await self.nlp.parse_shopping_intent(query)
    
    def create_llm_chain(self):
        """Create LLM chain for LangSmith evaluation."""
        return self.nlp
    
    async def run_dataset_evaluation(self):
        """Run evaluation on the test dataset."""
        dataset_manager = LangSmithDatasetManager()
        
        # Create dataset if it doesn't exist
        try:
            dataset_manager.create_test_dataset()
        except Exception as e:
            print(f"Dataset already exists or error: {e}")
        
        # Run evaluation
        results = dataset_manager.run_evaluation(self.create_llm_chain)
        
        # Get metrics
        metrics = dataset_manager.get_dataset_metrics()
        
        print("🎯 LangSmith Evaluation Results:")
        print("=" * 50)
        print(f"📊 Dataset: {metrics['dataset_name']}")
        print(f"🧪 Test Cases: {metrics['total_test_cases']}")
        print(f"✅ Success Rate: {metrics['success_rate']:.2%}")
        print(f"🎯 Average Accuracy: {metrics['average_accuracy']:.2%}")
        print(f"🔗 Project URL: {metrics['project_url']}")
        
        return results, metrics
```

## **Dataset Testing Script**

### **4. Create `scripts/test_dataset.py`:**

```python
import asyncio
import os
from dotenv import load_dotenv
from src.merchant_agent.dataset_manager import LangSmithDatasetManager
from scripts.shopping_agent import LangSmithShoppingAgent

load_dotenv()

async def run_comprehensive_test():
    """Run comprehensive LangSmith dataset testing for DevRel demo."""
    print("🧪 LangSmith Dataset Testing for AP2 Shopping Agent")
    print("=" * 60)
    
    dataset_manager = LangSmithDatasetManager()
    shopping_agent = LangSmithShoppingAgent()
    
    try:
        # 1. Create test dataset
        print("📝 Step 1: Creating test dataset...")
        dataset_id = dataset_manager.create_test_dataset()
        print(f"✅ Dataset created: {dataset_id}")
        
        # 2. Run evaluation
        print("\n🧪 Step 2: Running evaluation...")
        results, metrics = await shopping_agent.run_dataset_evaluation()
        
        # 3. Demo individual queries
        print("\n🎯 Step 3: Demo Individual Queries:")
        print("-" * 40)
        
        test_queries = [
            "I need a comfortable red shirt for work",
            "Find me affordable blue jeans under $50",
            "Show me quality running shoes for my morning jog"
        ]
        
        for query in test_queries:
            print(f"\n🔍 Query: '{query}'")
            intent = await shopping_agent.parse_shopping_intent(query)
            print(f"🤖 Parsed Intent: {intent}")
            
            search_results = await shopping_agent.search_products(query)
            products = search_results.get("data", {}).get("products", [])
            print(f"🛍️  Found {len(products)} products")
        
        print("\n🎉 LangSmith Dataset Testing Complete!")
        print(f"🔗 View results at: {metrics['project_url']}")
        
    except Exception as e:
        print(f"❌ Error during testing: {e}")
        print("💡 Make sure LANGSMITH_API_KEY is set in your .env file")

if __name__ == "__main__":
    asyncio.run(run_comprehensive_test())
```

## **Usage Instructions**

### **1. Setup LangSmith Evaluation:**

```bash
# Install LangSmith dependencies
uv sync --extra nlp

# Set up LangSmith API key
echo "LANGSMITH_API_KEY=ls__your_api_key_here" >> .env

# Run comprehensive dataset testing
uv run python scripts/test_dataset.py
```

### **2. Evaluation Features:**

#### **✅ Dataset Management:**
- **Test Case Creation** - Automated dataset creation from JSON
- **Example Management** - Add/update test cases programmatically
- **Version Control** - Track dataset changes over time

#### **✅ Performance Evaluation:**
- **Accuracy Metrics** - Field-level precision measurement
- **Success Rate** - Percentage of successful evaluations
- **Error Analysis** - Identify failure patterns and edge cases

#### **✅ Monitoring & Tracing:**
- **LLM Tracing** - Complete visibility into ChatGPT-4o-mini calls
- **Cost Tracking** - Monitor token usage and costs
- **Performance Metrics** - Response times and throughput

#### **✅ DevRel Benefits:**
- **Professional Testing** - Systematic evaluation approach
- **Data-Driven Demo** - Quantifiable results and metrics
- **LangSmith Showcase** - Platform capabilities demonstration
- **Production Ready** - Enterprise-grade testing methodology

## **Key Metrics to Track**

### **📊 Evaluation Metrics:**
- **Overall Accuracy** - Percentage of correct predictions
- **Field-Level Accuracy** - Precision for each intent field
- **Success Rate** - Percentage of successful evaluations
- **Query Performance** - Individual query analysis

### **📈 Performance Metrics:**
- **Response Time** - Average LLM response time
- **Token Usage** - Cost tracking per query
- **Throughput** - Queries processed per minute
- **Error Rate** - Failed evaluations percentage

### **🔍 Monitoring Dashboard:**
- **Real-time Metrics** - Live performance monitoring
- **Historical Trends** - Performance over time
- **Error Analysis** - Detailed failure investigation
- **Cost Analysis** - Usage and cost optimization

## **DevRel Demo Integration**

### **Enhanced Demo Script:**
```bash
# 1. Show the setup (2 minutes)
git clone <repo>
cd stripe-ap2
uv sync --extra nlp

# 2. Run LangSmith dataset testing (3 minutes)
uv run python scripts/test_dataset.py
# Watch LangSmith create dataset, run evaluation, show metrics!

# 3. Start the server (1 minute)
uv run uvicorn src.merchant_agent.main:app --reload

# 4. Show the web interface (2 minutes)
# Visit http://localhost:8000
# Type: "I need a comfortable red shirt for work"
# Watch the AP2 messages flow with LangSmith tracing!

# 5. Show LangSmith dashboard (2 minutes)
# Visit the project URL to see detailed traces and metrics
# Click "Buy Now" → Stripe Checkout → Real payment processing
```

### **Key Talking Points:**
1. **"Professional Testing"** - Systematic evaluation approach
2. **"Data-Driven Demo"** - Quantifiable results and metrics
3. **"LangSmith Showcase"** - Platform capabilities demonstration
4. **"Production Ready"** - Enterprise-grade testing methodology

## **Benefits for DevRel**

### **✅ Why This Evaluation Plan is Perfect for DevRel:**

1. **Professional Testing** - Shows systematic evaluation approach
2. **Data-Driven Demo** - Quantifiable results and metrics
3. **LangSmith Showcase** - Demonstrates platform capabilities
4. **Production Ready** - Enterprise-grade testing methodology
5. **Visual Impact** - LangSmith dashboard provides impressive visuals
6. **Scalable** - Easy to add more test cases and scenarios

The evaluation plan provides comprehensive testing and monitoring capabilities that make the AP2 shopping agent demo much more impressive and professional for DevRel content!
