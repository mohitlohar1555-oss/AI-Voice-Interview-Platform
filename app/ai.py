import os, json, re
import httpx

SYSTEM = "You are a fair, constructive interview coach. Evaluate only the candidate's answer against the question and expected concepts. Do not infer personality, intelligence, honesty, confidence, or employability. Return valid JSON only."

def demo_question(domain, n):
    bank = {
      "AWS":["What is IAM in AWS, and why do we use users, groups, and policies?","Explain the difference between a public subnet and a private subnet.","How would you make an EC2-hosted application highly available?","What is the purpose of an Application Load Balancer?","How would you monitor an AWS application and respond to an alarm?"],
      "DevOps":["What is DevOps, and what problem does it solve?","Explain a CI/CD pipeline with an example.","How do you manage secrets in a deployment pipeline?","What is the difference between continuous delivery and continuous deployment?","How would you investigate a failed production deployment?"],
      "Docker":["What is a Docker image, and how is it different from a container?","What is the purpose of a Dockerfile?","How do Docker volumes help persist data?","How would you reduce the size of a Docker image?","How do containers communicate with each other?"],
      "Linux":["How do you check disk usage and memory usage in Linux?","What is the difference between a process and a service?","How would you inspect logs when an application fails?","Explain file permissions in Linux.","How do you find which process is listening on a port?"],
      "Jenkins":["What is Jenkins, and where does it fit in CI/CD?","What is a Jenkinsfile?","How can Jenkins securely use credentials?","What is the difference between an agent and a controller?","How would you troubleshoot a failed Jenkins pipeline?"],
      "HR":["Tell me about yourself.","Why are you interested in this role?","Describe a challenge you faced while learning something technical.","How do you handle feedback?","What are your short-term career goals?"]
    }
    return bank.get(domain, bank["DevOps"])[(n-1) % 5]

async def chat(messages):
    key = os.getenv("AI_API_KEY", "").strip()
    if os.getenv("AI_MODE", "demo").lower() != "api" or not key:
        return None
    base = os.getenv("AI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("AI_MODEL", "gpt-4o-mini")
    async with httpx.AsyncClient(timeout=45) as client:
        r = await client.post(base + "/chat/completions",
          headers={"Authorization": "Bearer " + key},
          json={"model": model, "messages": messages, "temperature": 0.3})
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]

def parse_json(raw):
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.I)
    return json.loads(raw)

async def generate_question(req, n):
    prompt = f"""Create one interview question. Domain={req.domain}; type={req.interview_type}; experience={req.experience}; difficulty={req.difficulty}; question number={n}.
Return JSON only: {{"question":"...","focus":"...","expected_concepts":["..."]}}"""
    raw = await chat([{"role":"system","content":SYSTEM},{"role":"user","content":prompt}])
    if raw:
        try: return parse_json(raw)
        except Exception: pass
    return {"question":demo_question(req.domain,n),"focus":"Explain the concept, its purpose and a practical example.","expected_concepts":["accurate definition","purpose","practical example"],"demo":True}

async def evaluate_answer(req):
    prompt = f"""Evaluate this interview answer fairly.
Domain={req.domain}; type={req.interview_type}; experience={req.experience}; difficulty={req.difficulty}
Question: {req.question}
Candidate answer: {req.answer}
Score dimensions (maximum points): technical_correctness 35, relevance_and_completeness 25, communication_clarity 20, problem_solving_or_examples 10, grammar_and_fluency 10.
For HR, interpret technical correctness as role-relevant substance. Do not penalize accent, dialect, disability or non-native English. Evaluate clarity and structure, not accent.
Return JSON with keys scores (the five dimensions), total, verdict, strengths, improvements, ideal_answer_outline, follow_up_question."""
    raw = await chat([{"role":"system","content":SYSTEM},{"role":"user","content":prompt}])
    maxima = {"technical_correctness":35,"relevance_and_completeness":25,"communication_clarity":20,"problem_solving_or_examples":10,"grammar_and_fluency":10}
    if raw:
        try:
            data = parse_json(raw)
            scores = data.get("scores", {})
            scores = {k:max(0,min(m,int(scores.get(k,0)))) for k,m in maxima.items()}
            data["scores"] = scores
            data["total"] = sum(scores.values())
            return data
        except Exception: pass
    words = re.findall(r"\b[\w+#.-]+\b", req.answer.lower())
    scores = {
      "technical_correctness":min(35,8+round(len(set(words))*.75)),
      "relevance_and_completeness":min(25,round(len(words)*1.2)),
      "communication_clarity":min(20,5+round(len(set(words))*.45)),
      "problem_solving_or_examples":min(10,2+(4 if any(x in req.answer.lower() for x in ["example","because","first","then"]) else 0)),
      "grammar_and_fluency":min(10,3+(2 if req.answer.strip().endswith((".","!","?")) else 0)+min(5,round(len(words)/12)))
    }
    total=sum(scores.values())
    return {"scores":scores,"total":total,"verdict":"Partially Correct" if total>=45 else "Needs Improvement",
      "strengths":["You attempted the question."],"improvements":["Add accurate domain-specific concepts.","Explain steps in a clear sequence.","Include a practical example."],
      "ideal_answer_outline":["Define the concept.","Explain why it is used.","Give a practical example."],
      "follow_up_question":"Can you explain this with a practical project example?","demo":True}

async def final_report(domain, experience, evaluations):
    if not evaluations: return {"total":0,"summary":"No answers were submitted.","recommendations":["Complete an interview to receive feedback."]}
    avg=round(sum(x.get("total",0) for x in evaluations)/len(evaluations))
    prompt=f"Summarize this practice interview for {domain}, experience {experience}. Scores: {json.dumps(evaluations)}. Return JSON with summary and 3 recommendations."
    raw=await chat([{"role":"system","content":SYSTEM},{"role":"user","content":prompt}])
    if raw:
        try:
            d=parse_json(raw)
            return {"total":avg,"summary":d.get("summary","Interview completed."),"recommendations":d.get("recommendations",[])}
        except Exception: pass
    return {"total":avg,"summary":"Practice interview completed. Review each answer's feedback and apply the improvement points.",
      "recommendations":[f"Revise core concepts in {domain}.","Use a clear structure: definition, purpose, example.","Practice explaining one real project aloud."]}
