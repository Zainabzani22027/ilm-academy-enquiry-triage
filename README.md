# Ilm Academy Enquiry Triage Automation

## Project Overview

Ilm Academy Enquiry Triage is a Python-based enquiry management automation prototype designed to classify incoming student enquiries, identify their urgency, detect spam messages, and prepare suitable responses.

The system helps reduce manual work by organizing enquiries, maintaining processing logs, and routing uncertain or unsupported messages for human review.

A Streamlit dashboard provides a user interface for interacting with the enquiry management system.

## Key Features

- **Enquiry Classification:** Categorizes enquiries such as fee, timing, location, angry, vague, spam, and other.
- **Urgency Detection:** Identifies the priority level of incoming enquiries.
- **Spam Detection:** Flags suspected spam messages.
- **Automated Reply Drafting:** Prepares responses using the available knowledge sheet for supported questions.
- **Human Review:** Routes uncertain and unsupported enquiries to a human.
- **Action Logging:** Records enquiry processing results.
- **Human Approval:** Replies are not automatically sent.
- **Streamlit Dashboard:** Provides a dashboard interface for managing and reviewing enquiries.
- **Database Storage:** Uses SQLite for storing dashboard enquiry records.

## Technologies Used

- Python
- Streamlit
- SQLite
- Regular Expressions
- JSON
- CSV
- Git and GitHub

## Project Structure

```text
ilm-academy-enquiry-triage/
│
├── data/
│   ├── knowledge_sheet.json
│   └── sample_enquiries.csv
│
├── logs/
│   └── triage_log.jsonl
│
├── reports/
│   ├── run_output.json
│   ├── test_report.json
│   └── test_report.md
│
├── app.py
├── triage.py
├── .gitignore
└── README.md
```

Note: The SQLite database is generated locally and is excluded from GitHub through `.gitignore`.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Zainabzani22027/ilm-academy-enquiry-triage.git
```

### 2. Open the Project Folder

```bash
cd ilm-academy-enquiry-triage
```

### 3. Install Dependencies

Make sure Python is installed, then run:

```bash
py -m pip install streamlit
```

### 4. Run the Python Triage Script

```bash
py triage.py
```

### 5. Run the Streamlit Dashboard

```bash
py -m streamlit run app.py
```

Open the local URL displayed in the terminal to access the dashboard.

## Testing and Evaluation

The project includes a manually prepared sample dataset containing 36 synthetic enquiries.

Testing covers:

- Enquiry category classification
- Urgency classification
- Spam detection
- Handling of vague enquiries
- Routing uncertain enquiries for human review

The existing test report records:

- Category accuracy: 94.44%
- Urgency accuracy: 94.44%
- Spam detection accuracy: 100%

Detailed testing results are available in the `reports/` directory.

**Note:** These results are based on a small, manually prepared demonstration dataset. They do not establish real-world performance.

## Important Limitations

- The current system uses rule-based classification rather than a trained machine learning model.
- Knowledge sheet information must be verified before real-world use.
- Unsupported or uncertain enquiries require human review.
- No replies are sent automatically; human approval is required.
- The sample enquiries are synthetic and are intended for demonstration and testing.
- The system requires further testing before deployment in a real institution.

## Author

**Zainab**

Computer Science Student

## GitHub Repository

[Ilm Academy Enquiry Triage Automation](https://github.com/Zainabzani22027/ilm-academy-enquiry-triage)
