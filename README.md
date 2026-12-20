# Ilm Academy Enquiry Triage Automation

## Project Overview

Ilm Academy Enquiry Triage is a Python-based enquiry management automation prototype designed to classify incoming student enquiries, identify their urgency, detect spam messages, and prepare suitable responses.

The system helps reduce manual work by organizing enquiries and routing uncertain or unsupported messages for human review.

## Key Features

- **Enquiry Classification:** Categorizes enquiries such as fee, timing, location, angry, vague, spam, and other.
- **Urgency Detection:** Identifies the priority level of incoming enquiries.
- **Spam Detection:** Flags suspected spam messages.
- **Automated Reply Drafting:** Prepares responses using the available knowledge sheet for supported questions.
- **Human Review:** Routes uncertain and unsupported enquiries to a human.
- **Action Logging:** Records enquiry processing results.
- **Human Approval:** Replies are not automatically sent.

## Technologies Used

- Python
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
└── triage.py
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Zainabzani22027/ilm-academy-enquiry-triage.git
```

### 2. Open the Project Folder

```bash
cd ilm-academy-enquiry-triage
```

### 3. Run the Python Script

Make sure Python is installed.

```bash
py triage.py
```

## Testing and Evaluation

The project includes a sample dataset of 36 enquiries.

Testing covers:

- Enquiry category classification
- Urgency classification
- Spam detection
- Handling of vague enquiries

Detailed testing results are available in the `reports/` directory.

**Note:** The sample dataset is manually prepared for demonstration. Reported test accuracy should not be considered proof of real-world performance.

## Important Limitations

- The current system uses rule-based classification rather than a trained machine learning model.
- Knowledge sheet information must be verified before real-world use.
- Unsupported enquiries require human review.
- No replies are sent automatically; human approval is required.

## Author

**Zainab**

Computer Science Student

## GitHub Repository

[Ilm Academy Enquiry Triage Automation](https://github.com/Zainabzani22027/ilm-academy-enquiry-triage)
