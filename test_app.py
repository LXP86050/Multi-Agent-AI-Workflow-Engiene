from app.workflow.graph import run_workflow
import os

if __name__ == "__main__":
    os.environ["MOCK_LLM"] = "true"
    print("Running mock Multi-Agent Workflow...")
    result = run_workflow("Write a Python script to sort an array using merge sort")
    
    print("\n--- Workflow Result ---")
    print(f"Final Code:\n{result['final_code']}")
    print(f"\nFinal Tests:\n{result['final_tests']}")
    print(f"\nReview Feedback:\n{result['review_feedback']}")
    print(f"\nTotal Graph Iterations: {result['iterations']}")
    print("--- Success ---")
