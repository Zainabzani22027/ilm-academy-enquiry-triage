# Test report

- Enquiries tested: **36**
- Category accuracy: **94.4%**
- Urgency accuracy: **94.4%**
- Spam-flag accuracy: **100.0%**

| Category | Samples | Category correct | Accuracy |
|---|---:|---:|---:|
| angry | 4 | 4 | 100.0% |
| fee | 5 | 5 | 100.0% |
| location | 4 | 4 | 100.0% |
| other | 8 | 8 | 100.0% |
| spam | 5 | 5 | 100.0% |
| timing | 5 | 5 | 100.0% |
| vague | 5 | 3 | 60.0% |

## Mismatches

- **S26**: expected vague / normal; got other / normal — Hi, can you help me?
- **S27**: expected vague / normal; got vague / low — Need details.
- **S28**: expected vague / normal; got other / normal — Tell me more about the academy.
- **S29**: expected vague / normal; got vague / low — Hello???

**Caution:** rules were built alongside these examples, so scores are optimistic. Test on unseen, independently labelled enquiries before deployment.
