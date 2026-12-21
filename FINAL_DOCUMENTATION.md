# Ilm Academy Enquiry Triage System
## Final Process Map and Failure Note

### 1. Process Map

```mermaid
flowchart TD
    A[Student submits enquiry] --> B[System receives message]
    B --> C[Classify enquiry]
    C --> D[Check urgency and spam]
    D --> E{Spam detected?}
    E -->|Yes| F[Quarantine - No Reply]
    E -->|No| G{Confidence sufficient?}
    G -->|No| H[Human Review]
    G -->|Yes| I[Generate reply from Knowledge Sheet]
    I --> J{Reply available?}
    J -->|No| H
    J -->|Yes| K[Save draft for approval]
    K --> L[Human reviews draft]
    L --> M{Approve or Reject?}
    M -->|Approve| N[Mark Approved]
    M -->|Reject| O[Mark Rejected]
    H --> P[Human handles enquiry manually]
    F --> Q[Log action]
    N --> Q
    O --> Q
    P --> Q
```

### 2. System Workflow

1. Student submits an enquiry through the Streamlit dashboard.
2. The system analyses the message using rule-based classification.
3. It identifies the enquiry category, urgency and spam status.
4. Spam messages are quarantined without generating replies.
5. Low-confidence or unsupported enquiries are sent for human review.
6. Reply drafts are generated using the knowledge sheet.
7. A human reviews and approves or rejects the draft.
8. All important actions are recorded in the JSONL log file.

### 3. Failure Note

**Project:** Ilm Academy Enquiry Triage System

**Failure and Limitations Identified:**

- Rule-based classification may incorrectly classify unusual or complex messages.
- Vague enquiries may receive the `other` category and require manual review.
- Low-confidence predictions are routed to human review instead of generating automatic replies.
- Incorrect or outdated knowledge-sheet information could produce inaccurate draft replies.
- Spam detection may not identify every spam message.
- The system does not automatically send emails.
- Human approval status is recorded, but actual email delivery is not implemented.
- The application uses SQLite for local demonstration and testing.

### 4. Testing Summary

The project was evaluated using 36 synthetic sample enquiries.

| Evaluation | Reported Result |
|---|---:|
| Category Accuracy | 94.44% |
| Urgency Accuracy | 94.44% |
| Spam Detection Accuracy | 100% |

These figures represent the earlier synthetic test report, not guaranteed real-world performance.

### 5. Future Improvements

- Improve classification using a trained machine-learning model.
- Add real email integration.
- Add secure user authentication and role-based access.
- Verify the academy's actual fee, timing and location information.
- Test with a larger set of real, appropriately anonymized enquiries.

### 6. Conclusion

The Ilm Academy Enquiry Triage System demonstrates automated enquiry classification, urgency detection, spam filtering, knowledge-based reply drafting, human review and action logging.

Human approval is required before any reply can be sent. The current application is a working demonstration and does not automatically send emails.