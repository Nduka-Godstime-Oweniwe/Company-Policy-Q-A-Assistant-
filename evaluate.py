
from pathlib import Path
import requests
import pandas as pd
import os
from dotenv import load_dotenv

# Get project directory
BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR/".env")
EVALUATION_DIR = BASE_DIR / "Evaluation"
APP_HOST=os.getenv("APP_HOST","127.0.0.1")
PORT=int(os.getenv("PORT",8000))

# API endpoint
API_URL = f"http://{APP_HOST}:{PORT}/ask"


def run_evaluation():

    # Read test questions
    questions = pd.read_csv(EVALUATION_DIR / "test_questions.csv")

    # Store results
    results = []

    for _, row in questions.iterrows():

        question_id = row["id"]
        question = row["question"]

        print(f"\nProcessing question {question_id}: {question}")

        try:
            # Send question to FastAPI
            response = requests.post(
                API_URL,
                json={"question": question},
                timeout=180
            )

            response.raise_for_status()

            data = response.json()

            # Extract citations
            citations = []

            for citation in data.get("citations", []):
                citation_value = (
                    f'{citation["doc_id"]}#{citation["section"]}'
                )
                citations.append(citation_value)

            # Store API response
            results.append({
                "id": question_id,
                "question": question,
                "answered": data["answered"],
                "answer": data["answer"],
                "citations": ";".join(citations),
                "outcome": "",
                "notes": ""
            })

            print(f"Question {question_id} completed.")

        except requests.exceptions.RequestException as e:

            print(f"Request failed for question {question_id}: {e}")

            results.append({
                "id": question_id,
                "question": question,
                "answered": "",
                "answer": f"API Error: {e}",
                "citations": "",
                "outcome": "",
                "notes": "API request failed; rerun this question."
            })

        except (KeyError, ValueError) as e:

            print(f"Invalid API response for question {question_id}: {e}")

            results.append({
                "id": question_id,
                "question": question,
                "answered": "",
                "answer": f"Invalid API response: {e}",
                "citations": "",
                "outcome": "",
                "notes": "API response did not contain the expected fields."
            })

    # Convert results to DataFrame
    results_df = pd.DataFrame(results)

    # Save results inside Evaluation folder
    results_path = EVALUATION_DIR / "results.csv"

    results_df.to_csv(results_path, index=False)

    print("\n" + "=" * 40)
    print("EVALUATION COMPLETED")
    print("=" * 40)
    print(f"Total questions: {len(questions)}")
    print(f"Results saved to: {results_path}")


if __name__ == "__main__":
    run_evaluation()
