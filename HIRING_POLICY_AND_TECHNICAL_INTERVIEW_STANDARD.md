# HRL International Private Limited: Engineering Hiring Policy & Technical Evaluation Standard
**Version 4.0 · Effective December 8, 2026**  
**Company:** HRL International Private Limited™  
**Headquarters:** Mangaluru, Karnataka, India (Global Operations: San Francisco / US LLC Track)  
**Company Motto:** *"We Can Do Everything Related To Software Sector Without Any Excuses!"*  
**Official Contact:** `hrlinternationalprivatelimited@gmail.com`  
**Official Portal:** https://hrlpavan.github.io/hrl-international-website-/

---

## 1. Hiring Philosophy (Top-MNC AI-Native Standard)
At **HRL International Private Limited™**, we do not test candidates on memorizing syntax or solving artificial whiteboard trivia. Modern top-tier engineering teams ship production systems using AI-assisted workflows.

Accordingly, **Gemini is officially provided and permitted during the HRL Technical Test Round**. However, using AI does not lower the bar; it raises the bar. We evaluate **architectural judgment, debugging speed, verification rigor, security awareness, and end-to-end ownership**.

### Core Non-Negotiables
1. **Merit & Output Only:** Selection is strictly based on verified engineering output, problem-solving clarity, and integrity.
2. **Zero Excuses, Full Ownership:** Candidates must understand, explain, and defend every single line of code they submit, whether written manually or generated with Gemini.
3. **Verification Over Guessing:** Unverified code is considered broken code. Every submission must include runnable tests, edge-case handling, and deterministic checks.
4. **NDA & IP Integrity:** All company codebases, client datasets, and proprietary architectures remain 100% confidential under HRL's IP & Copyright Policy.

---

## 2. The 3-Round Top-MNC Interview Pipeline

### Round 1: AI-Native Practical Build & Gemini Test Round (60 to 90 Minutes)
- **Format:** Live or timed hands-on engineering challenge where **Gemini is provided** to the candidate.
- **What Is Evaluated:**
  - How effectively you decompose an ambiguous product requirement into clean modules.
  - How you prompt, constrain, and audit Gemini's output instead of blindly copy-pasting.
  - Whether your code handles edge cases (timeouts, invalid inputs, concurrency, auth checks) and passes automated tests.
- **Strict Rules:**
  - You must be able to explain every function, data structure, and trade-off in your solution.
  - Submitting unreviewed code that fails basic edge cases or contains hardcoded secrets results in immediate rejection.

### Round 2: System Design, Architecture & Live Debugging Deep-Dive (45 to 60 Minutes)
- **Format:** Interactive technical discussion with Lead Architects (no AI assistance for core reasoning; focused on real-world trade-offs).
- **Focus Areas:**
  - API & database schema design, caching, rate limiting, and failure recovery.
  - Debugging a broken production trace or slow query live.
  - Model Context Protocol (MCP) / AI agent orchestration, deterministic guardrails, and cost/latency budgets.

### Round 3: Security, Code Quality & Leadership Bar (30 Minutes)
- **Format:** Final executive & engineering culture review with Founder/Leadership (`Pavan Kumar Sadashiv` / Directorate).
- **Focus Areas:**
  - Security hygiene (OWASP Top 10, secret management, least privilege, input validation).
  - Communication clarity, async documentation discipline, and deadline reliability.

---

## 3. Official Technical Question Bank (By Track)

### Track A: Full-Stack & Backend Systems (Next.js, TypeScript, Python/FastAPI, Go)
1. **Idempotent Webhook & Payment Handler (Gemini Test Round):** Build a webhook endpoint for Stripe/Whop/Contra events that verifies HMAC signatures, prevents duplicate processing under concurrent retries, and logs audit events safely.
2. **Rate Limiter & API Gateway:** Design a distributed rate limiter (token bucket vs. sliding window) for a multi-tenant AI API. How do you handle Redis failover?
3. **Database Query & N+1 Debugging:** Given a slow endpoint executing 200+ queries per request, diagnose the N+1 bottleneck, add composite indexing, and verify latency drop with a benchmark.
4. **Auth & Session Hardening:** Identify and fix CSRF, broken object-level authorization (BOLA/IDOR), and JWT validation flaws in a sample FastAPI/Node service.

### Track B: AI Engineering, Agents & MCP Servers
1. **Production MCP Server Build (Gemini Test Round):** Build a Model Context Protocol (MCP) tool server with strict JSON schema validation, read/write separation, timeout handling, and structured error responses.
2. **Deterministic Guardrails:** How do you prevent an autonomous agent from executing destructive writes or hallucinating tool parameters in production?
3. **RAG & Latency Optimization:** A retrieval pipeline takes 4.2s per query and hallucinates on out-of-domain questions. Propose and implement chunking, hybrid search, and confidence-gating fixes.
4. **Local Inference & Memory Budgeting:** Explain KV-cache memory growth with context length and how quantized/local runtimes (CUDA / Apple Silicon MLX) stay within VRAM limits.

### Track C: Media Engineering, DaVinci Resolve VFX & GPU Compute
1. **Automated Timeline Generation (Gemini Test Round):** Parse a transcript + beat timestamps and generate a valid multi-track FCP7 XML timeline with non-overlapping clips and sidechain audio ducking keyframes.
2. **GPU Shader / Frame Pipeline:** Explain why zero-copy GPU memory pipelines outperform CPU-GPU roundtrips for 4K 60fps real-time color grading and OpenFX plugins.

### Track D: Cybersecurity & DevSecOps
1. **Secret & Supply-Chain Audit (Gemini Test Round):** Audit a sample repository and CI workflow for leaked credentials, unsafe `eval`/shell injection, dependency confusion, and overly permissive GitHub Actions tokens.
2. **Zero-Trust Sandboxing:** Design an isolated execution sandbox for running untrusted user/agent scripts with strict network egress and filesystem boundaries.

---

## 4. Candidate Scoring Rubric (100-Point Top-MNC Scale)

| Criteria | Weight | What "Strong Hire (85+)" Looks Like |
| :--- | :---: | :--- |
| **Correctness & Edge Cases** | 30% | Zero crashes, clean validation, passes all happy-path + failure-mode tests |
| **AI / Gemini Leverage & Audit** | 20% | Uses Gemini for speed while catching bugs, hallucinations, and security gaps |
| **Architecture & Code Quality** | 20% | Modular, readable, zero duplicated logic, clean error handling |
| **Security & Reliability** | 15% | No hardcoded secrets, proper auth/input sanitization, idempotent writes |
| **Explanation & Ownership** | 15% | Explains every design choice and trade-off clearly without bluffing |

---

## 5. How to Apply & Work With HRL International
- **Official Website:** https://hrlpavan.github.io/hrl-international-website-/
- **Leadership & Divisions:** https://hrlpavan.github.io/hrl-international-website-/leadership.html
- **Corporate Verification & Policies:** https://github.com/hrlpavan/hrlpavan/blob/main/CORPORATE_VERIFICATION.md
- **Send Your Application / GitHub / Portfolio:** Email `hrlinternationalprivatelimited@gmail.com` with subject `"Application: [Track Name] - [Your Name]"` and include your GitHub/GitLab profile + 2 best live projects.
