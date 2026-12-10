# Company Policy Q&A Assistant

A Retrieval-Augmented Generation (RAG) application that answers employee questions using company policy documents.

The application retrieves relevant information from policy documents using semantic search, passes the retrieved context to Google's Gemini API, and generates answers supported by citations.

If the available policy documents do not contain sufficient information to answer a question, the assistant refuses to answer rather than generating unsupported information.

## Features

- **Semantic Search:** Retrieves relevant policy information using text embeddings and cosine similarity.
- **AI-Powered Responses:** Uses Google's Gemini API to generate natural-language answers.
- **Citation Generation:** Provides document IDs, section numbers, and supporting quotes.
- **Refusal Mechanism:** Avoids answering questions when the available policy documents do not contain sufficient information.
- **REST API:** Exposes the assistant through a FastAPI application.
- **Input Validation:** Validates incoming questions and rejects empty or excessively long inputs.
- **Error Handling:** Returns appropriate HTTP error responses when validation or internal operations fail.
- **Evaluation Script:** Automatically tests the assistant against a predefined set of questions and saves the results to a CSV file.

## Technologies Used

- Python
- FastAPI
- Google Gemini API
- Sentence Transformers
- Scikit-learn
- Pandas
- Requests
- Uvicorn
- Python-dotenv

## Project Structure

```text
Company-Policy-Q-A-Assistant/
│
├── Evaluation/
│   ├── test_questions.csv
│   └── results.csv
│
├── Policies/
│   ├── annual_leave.md
│   ├── sick_leave.md
│   └── remote_work.md
│
├── Rag/
│   ├── __init__.py
│   ├── chunk.py
│   ├── embed.py
│   └── llm.py
│
├── api.py
├── evaluate.py
├── requirements.txt
├── .env
├── .env.example
├── .gitignore
└── README.md
```

**Directory descriptions:**

- `Policies/`: Contains the company policy documents used as the knowledge base.
- `Rag/`: Contains the modules responsible for document processing, embedding generation, semantic retrieval, prompt construction, and Gemini response generation.
- `Evaluation/`: Contains the evaluation questions and the CSV file generated after evaluation.
- `api.py`: Initializes the RAG components and exposes the application through FastAPI endpoints.
- `evaluate.py`: Sends evaluation questions to the running API and saves the responses.
- `.env`: Stores environment variables and sensitive configuration.
- `.env.example`: Provides an example of the required environment variables without exposing actual credentials.
- `requirements.txt`: Contains the Python dependencies required to run the project.

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Nduka-Godstime-Oweniwe/Company-Policy-Q-A-Assistant-.git
cd Company-Policy-Q-A-Assistant-
```

### 2. Create a virtual environment

It is recommended to use a virtual environment to keep the project's dependencies separate from other Python projects.

```bash
python -m venv venv
```

### 3. Activate the virtual environment

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**

```cmd
venv\Scripts\activate.bat
```

After activation, your terminal should display `(venv)` before the command prompt.

### 4. Install dependencies

Install all the required packages using:

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the root directory of the project.

Add the following configuration:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-2.5-flash
APP_HOST=127.0.0.1
PORT=8000
TOP_K=3
```

Replace `your_gemini_api_key` with your actual Gemini API key.

**Environment variable descriptions:**

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | API key used to authenticate requests to Google's Gemini API. |
| `GEMINI_MODEL` | Gemini model used to generate answers. |
| `APP_HOST` | Host address on which the FastAPI server runs. |
| `PORT` | Port on which the API server listens. |
| `TOP_K` | Intended retrieval configuration; verify that this variable is actually used by your current implementation. |

The application uses these variables to configure its AI service and server.

**Security:** Never commit your actual `.env` file or API key to GitHub.

## Running the Application

### 1. Start the API server

From the project's root directory, ensure your virtual environment is activated and run:

```bash
python api.py
```

When the application starts, it performs some initialization tasks:

1. Loads the environment variables.
2. Loads the Sentence Transformer model (`all-MiniLM-L6-v2`).
3. Reads and processes the policy documents.
4. Generates embeddings for the policy text.
5. Prepares the retrieved policy information for semantic search.
6. Starts the FastAPI server.

**Important:**

The first startup may take some time, especially if the Sentence Transformer model has not been downloaded previously.

After running `python api.py`, wait approximately **9–15 seconds** for the model and policy embeddings to load and for the server to start before sending requests. The actual time may vary depending on your computer and whether the model needs to be downloaded.

Wait until the terminal displays a message similar to:

```text
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000
```

Do not close this terminal while using the API. The server must remain running to receive requests.

### 2. Access the API

By default, the API is available at:

```text
http://127.0.0.1:8000
```

The host and port can be changed through the `.env` configuration.

### 3. Access the interactive API documentation

FastAPI automatically generates interactive API documentation.

Open the following URL in your browser:

```text
http://127.0.0.1:8000/docs
```

The documentation allows you to:

- View the available API endpoints.
- Inspect request and response formats.
- Submit test questions directly from your browser.
- View response data and HTTP status codes.

## API Endpoints

### 1. Health Check

**Endpoint:**

```http
GET /health
```

Checks whether the API server is running.

**Example URL:**

```text
http://127.0.0.1:8000/health
```

**Example response:**

```json
{
    "status": "ok"
}
```

A successful response indicates that the API is running.

### 2. Ask a Question

**Endpoint:**

```http
POST /ask
```

Accepts an employee's question, retrieves relevant policy information, generates an answer, and returns supporting citations.

**Request body:**

```json
{
    "question": "How many annual leave days do full-time employees receive?"
}
```

**Example successful response:**

```json
{
    "question": "How many annual leave days do full-time employees receive?",
    "answered": true,
    "answer": "Full-time employees receive 20 working days of annual leave per calendar year after completing probation.",
    "citations": [
        {
            "doc_id": "annual_leave",
            "section": "1",
            "quote": "Full-time employees receive 20 working days per calendar year after completing probation."
        }
    ]
}
```

**Response field descriptions:**

| Field | Description |
|---|---|
| `question` | The original question submitted by the user. |
| `answered` | Indicates whether the assistant found sufficient information to answer the question. |
| `answer` | The generated answer or refusal message. |
| `citations` | Supporting policy references used to generate the answer. |

Each citation contains:

- `doc_id`: The policy document's filename without its file extension.
- `section`: The section number associated with the retrieved policy text.
- `quote`: The supporting text retrieved from the policy document.

**Example refusal response:**

```json
{
    "question": "Can employees bring pets to the office?",
    "answered": false,
    "answer": "The policy documents do not contain information about this.",
    "citations": []
}
```

When the policy documents do not contain sufficient information, the assistant returns `answered: false` and an empty citations list.

### Input Validation and Error Responses

The `/ask` endpoint validates incoming questions.

- Questions must contain between 1 and 1000 non-whitespace characters.
- Empty questions are rejected.
- Questions exceeding the maximum permitted length are rejected.

**Example validation error:**

```json
{
    "error": "Question must contain 1 to 1000 non-whitespace characters."
}
```

Invalid requests return HTTP 422 or another configured client-error status.

Internal application failures return HTTP 500 with a short error message.

## Evaluation

The project includes an evaluation script that tests the assistant against a predefined collection of questions.

The evaluation questions are stored in:

```text
Evaluation/test_questions.csv
```

The CSV file contains the questions and their corresponding IDs.

### Running the Evaluation

**Important:** The API server must already be running before executing the evaluation script.

Follow these steps:

**Step 1:** Open your first terminal and start the API:

```bash
python api.py
```

Wait approximately 9–15 seconds for initialization to complete. Confirm that Uvicorn reports that the server is running.

**Step 2:** Open a second terminal in the project directory.

**Step 3:** Activate the virtual environment in the second terminal.

For PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

**Step 4:** Run the evaluation script:

```bash
python evaluate.py
```

The evaluation script automatically:

1. Reads the questions from `Evaluation/test_questions.csv`.
2. Constructs the API endpoint using the configured host and port.
3. Sends each question to the `/ask` endpoint.
4. Collects the generated answers and citations.
5. Records request failures or invalid API responses.
6. Saves the results to `Evaluation/results.csv`.

The evaluation script does not start the API server automatically. It sends requests to an already-running server.

### Evaluation Output

After execution, the results are saved in:

```text
Evaluation/results.csv
```

The output contains the following columns:

| Column | Description |
|---|---|
| `id` | Unique identifier for the evaluation question. |
| `question` | The question sent to the assistant. |
| `answered` | Indicates whether the assistant answered the question. |
| `answer` | The generated answer or error information. |
| `citations` | Retrieved document IDs and section numbers. |
| `outcome` | Evaluation classification. |
| `notes` | Additional observations about the result. |

The `outcome` field can be used to classify responses as:

- `correct`
- `partially_correct`
- `incorrect`
- `correct_refusal`
- `wrong_refusal`
- `missed_refusal`

These classifications should reflect whether the generated answer and citations correctly address the expected result.

### Evaluation Results

The evaluation was performed using 15 test questions.

| Metric | Result |
|---|---:|
| Total questions | 15 |
| Correct answers | 12 |
| Correct refusals | 3 |
| Total correct outcomes | 15 |
| Success rate | 100% |

The results are saved in `Evaluation/results.csv`.

*Note: These figures reflect the current evaluation run and should be updated if the results change.*

## Troubleshooting

### 1. The API is not responding

If requests fail immediately after running `api.py`:

- Wait for the model and embeddings to finish loading.
- Check that the terminal displays the Uvicorn running message.
- Confirm that the host and port in your `.env` file match the URL being used.
- Ensure the API server is still running.

### 2. Connection refused when running `evaluate.py`

This usually means the evaluation script cannot connect to the API server.

Check that:

- `api.py` is running in another terminal.
- The virtual environment is activated in the terminal running the API.
- The configured `APP_HOST` and `PORT` are correct.
- No firewall or other application is blocking the connection.

### 3. Gemini API errors

If the assistant returns an internal server error:

- Confirm that `GEMINI_API_KEY` is correctly configured.
- Check that the API key is valid.
- Confirm that the configured Gemini model is available to your account.
- Check your internet connection and Gemini API availability.

### 4. Missing Python packages

If Python reports `ModuleNotFoundError`, ensure that the virtual environment is activated and install the dependencies again:

```bash
pip install -r requirements.txt
```

## Security

- API credentials are stored in environment variables.
- The `.env` file is excluded from version control.
- A `.env.example` file provides the required configuration variables without exposing actual credentials.
- The application does not require users to place API keys directly in the source code.

## Limitations

- Answers are restricted to information available in the provided policy documents.
- Answer quality depends on the relevance and quality of the retrieved policy information.
- The assistant may refuse questions when the retrieved context does not provide sufficient information.
- Responses depend on the availability of the Gemini API.
- The current application exposes a REST API rather than a dedicated web-based user interface.

## Future Improvements

- Improve document chunking and retrieval accuracy.
- Add support for more document formats.
- Improve citation validation and consistency.
- Introduce a web-based user interface.
- Expand the evaluation dataset.
- Add automated evaluation of answer correctness.

## Author

Developed as a Retrieval-Augmented Generation (RAG) project demonstrating semantic search, text embeddings, prompt engineering, citation generation, API development, and basic evaluation.