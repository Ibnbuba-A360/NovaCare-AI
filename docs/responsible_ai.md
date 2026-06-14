# NovaCare AI - Responsible AI & Ethics

## Medical Disclaimer

NovaCare AI is an **informational tool only**. It does not provide medical advice, diagnosis, or treatment. All outputs are generated via pattern matching and carry significant uncertainty. Users must always consult a qualified healthcare professional for any medical concern. In an emergency, call **999 / 112 / 911** immediately.

## Privacy & Data Protection

### Zero-PHI Policy
- **No personal health information is stored server-side.**
- Symptoms, profiles, and medical histories remain in browser `localStorage`.
- The backend receives symptoms only for real-time analysis and does not log them.
- Analytics are fully anonymous: only event types, timestamps, and hashed technical metadata.

### User Control
- Users can delete all data instantly via the "Sign Out" button.
- No accounts, no passwords, no tracking cookies.

## Transparency

### Confidence Scoring
Every analysis includes:
- A **0-100% confidence score** with visual indicator.
- An explanation of what the score means.
- Warnings when confidence is low.

### Source Citations
Condition matches include references to the keyword patterns and clinical heuristics used.

### Risk Explanations
Risk levels are accompanied by human-readable explanations of the contributing factors.

## Bias Mitigation

### Condition Database Review
The symptom-to-condition mapping is regularly audited to ensure:
- Equitable representation across age groups, genders, and ethnicities.
- Avoidance of stereotypes in symptom interpretation.
- Inclusion of conditions that disproportionately affect underrepresented groups.

### Limitations Disclosure
The system explicitly states:
- It cannot diagnose.
- It may miss rare conditions.
- It is not a substitute for clinical judgement.

## Hallucination Detection

### Low-Confidence Warnings
When pattern-matching confidence is below 60%, the system warns the user that results may be unreliable.

### Risk-Confidence Mismatch Detection
If high-risk symptoms are detected with low confidence, the system flags this for human review.

### Non-Specific Symptom Handling
When symptoms do not match known patterns, the system defaults to a general advisory rather than inventing a specific condition.

## Human-in-the-Loop

### Approval Workflow
Users must actively review and acknowledge analysis results before any action is suggested. There is no automated decision-making.

### Emergency Override
If emergency keywords are detected, the system immediately halts analysis and directs the user to emergency services.

## Failure Mode Handling

### Service Degradation
If the backend is unavailable, the frontend gracefully falls back to client-side analysis.

### Input Validation
All API inputs are validated to prevent injection, overflow, or malformed data from causing incorrect outputs.

## Future Improvements

1. **Multilingual Support**: Expand condition database to support non-English symptom descriptions.
2. **LLM Integration**: Add optional LLM layer with retrieval grounding, maintaining the same privacy guarantees.
3. **Clinical Validation**: Partner with medical institutions to validate condition mappings.
4. **Accessibility**: Enhance WCAG 2.1 AA compliance.
