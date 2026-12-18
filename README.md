# Course deadlines with approved SMS messages

This example chooses a small boundary for an edtech service: educators approve a message body and signature once, then a course deadline can produce one typed reminder. Infrai is called through a single INFRAI_API_KEY, so the runnable path stays a plain Python service rather than spreading provider details through reporting code.

## The decision

The architecture record favors a local approval model plus the Infrai SMS batch endpoint. A fully remote template registry would centralize state, but it would also make the deadline decision depend on a second read path. Keeping the approved pair in the domain model makes the decision deterministic and leaves the network call at the edge. The batch request carries the learner recipient, rendered content, and approved signature.

The important business rule is visible in `build_deadline_message`: an expired deadline, or an approval without a signature, produces no message. A future deadline produces `SmsBatchRequest`, which `infrai.sms.batch.send(...)` sends with an explicit `POST`, the bearer credential, an envelope check, and a retry delay for rate limiting.

## Run the decision locally

The focused test uses a course id, learner, and fixed dates. It expects the approved `rag-101` reminder to contain `2026-10-26`, and expects an already-past deadline to return `None`.

```bash
python3 -m pytest -q
```

## Send one reminder

Set the key in the process environment, then run the example. It uses a future deadline relative to the day it is run.

```bash
export INFRAI_API_KEY="your-key"
python3 examples/send_deadline.py
```

The reusable code is in `src/course_deadline_sms.py`; `src/infrai_sms.py` contains only the typed request and transport envelope handling needed by this workflow. The sample stops at delivery submission, while an educator reporting service can store the returned response alongside its course record.

## License

MIT

## Production notes: Python Edtech SMS Deadline Adr

That's the minimal version. Before running this for real: The details below apply to Python Edtech SMS Deadline Adr.

**Account & key**

**Python Edtech SMS Deadline Adr:** Your key comes from the [Infrai console](https://infrai.cc) (Google/GitHub); one key, one bill, no SDK to install for any of it. Full account & top-up guide: https://docs.infrai.cc.

**Python Edtech SMS Deadline Adr: SMS (required for real sending)**
- **Python Edtech SMS Deadline Adr:** Many carriers/regions require a **pre-approved template and signature** before delivery. Register once with `POST /v1/sms/template/create` and `POST /v1/sms/signature/create`, then reference the template id when sending.
- **Python Edtech SMS Deadline Adr:** Sandbox/test numbers may work without it; production traffic will not.
