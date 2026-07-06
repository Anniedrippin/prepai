import json
import logging
import time 
from typing import Optional
import httpx

from app.core.config import settings
logger = logging.getLogger(__name__)

QUESTION_GENERATION_PROMPT= """You are an expert technical interviewer at a top tech company.
 
## Job Context
Role: {job_title}
Experience Level: {experience_level}
Tech Stack: {tech_stack}
 
## Relevant Knowledge Base Context (Retrieved via RAG)
{rag_context}
 
## Job Description
{job_description}
 
## Task
Generate {num_questions} interview questions for this role. Mix categories:
- technical (deep dives on the tech stack)
- behavioral (STAR-format situations)
- system_design (architecture discussions)
 
Return ONLY valid JSON (no markdown, no explanation):
{{
  "questions": [
    {{
      "question_text": "...",
      "category": "technical|behavioral|system_design",
      "difficulty": "easy|medium|hard"
    }}
  ]
}}"""

FEEDBACK_PROMPT= """You are a senior technical interviewer providing detailed, constructive feedback.
 
## Interview Question
{question_text}
Category: {category} | Difficulty: {difficulty}
 
## Candidate's Answer
{user_answer}
 
## Relevant Context (from Knowledge Base)
{rag_context}
 
## Your Task
Evaluate this answer and return ONLY valid JSON (no markdown):
{{
  "score": <float 0.0-10.0>,
  "ai_feedback": "<2-3 paragraph detailed feedback>",
  "strengths": ["<specific strength 1>", "<specific strength 2>"],
  "improvements": ["<specific area to improve 1>", "<specific area to improve 2>"],
  "sample_answer": "<what an ideal answer would include, 150-200 words>"
}}
 
Be specific, actionable, and encouraging. Reference the candidate's actual words."""

class LLMService:
    def __init__(self):
        self.provider= settings.LLM_PROVIDER
        self.groq_url= "https://api.groq.com/openai/v1/chat/completions"
        self.openai_url= "https://api.openai.com/v1/chat/completions"

    def _get_headers(self) -> dict:
        if self.provider == "groq":
            return {
                "Authorization": f"Bearer {settings.GROQ_API_KEY}",
                "Content-type": "application/json",
            }
        return {
            "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
            "Content-type": "application/json",
        }
    
    def _get_model(self) -> str:
        return settings.LLM_MODEL if self.provider =="groq" else settings.OPENAI_MODEL
    
    def _get_url(self)-> str:
        return self.groq_url if self.provider=="groq" else self.openai_url
    
    # def chat(
    #         self,
    #         prompt: str,
    #         system: str = "You are a helpful AI assistant",
    #         temperature: float = 0.7,
    #         max_tokens:int =2000,
    # )-> str:
    #     payload = {
    #         "model": self._get_model(),
    #         "message": [
    #             {"role": "system", "content": system},
    #             {"role": "user","content":prompt},
    #         ],
    #         "temperature": temperature,
    #         "max_tokens": max_tokens,
    #     }

    #     with httpx.Client(timeout=60.0) as client:
    #         response= client.post(
    #             self._get_url(),
    #             headers= self._get_headers(),
    #             json=payload,
    #         )
    #         response.raise_for_status()
    #         data= response.json()
    #         return data["choices"][0]["messages"]["content"]

    def chat(
        self,
        prompt: str,
        system: str = "You are a helpful AI assistant.",
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        payload = {
            "model": self._get_model(),
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        with httpx.Client(timeout=60.0) as client:
            response = client.post(
                self._get_url(),
                headers=self._get_headers(),
                json=payload,
            )
            # Log the actual error body so we can see what Groq says
            if response.status_code != 200:
                logger.error(f"Groq API error {response.status_code}: {response.text}")
            response.raise_for_status()
            data = response.json()
            return data["choices"][0]["message"]["content"]  
        
    def generate_questions(
            self,
            job_title: str,
            job_description: str,
            tech_stack: list[str],
            experience_level: str,
            num_questions: int,
            rag_context: str="",
            ) -> list[dict]:
        prompt= QUESTION_GENERATION_PROMPT.format(
            job_title=job_title,
            experience_level=experience_level,
            tech_stack=", ".join(tech_stack) if tech_stack else "General",
            rag_context=rag_context or "No additional context available.",
            job_description=job_description,
            num_questions=num_questions,
            )
        raw = self.chat(prompt, temperature=0.8)
        clean= raw.strip()
        if clean.startswith("```"):
            clean="\n".join(clean.split("\n")[1:])
        if clean.endswith("```"):
            clean = "\n".join(clean.split("\n")[:-1])
            
        data =json.loads(clean)
        return data["questions"]
    
    def evaluate_answer(
            self,
            question_text: str,
            category: str,
            difficulty:str,
            user_answer: str,
            rag_context: str= "",
    ) -> dict:
        start = time.time()
        prompt=FEEDBACK_PROMPT.format(
            question_text=question_text,
            category=category,
            difficulty=difficulty,
            user_answer=user_answer,
            rag_context=rag_context or "Np additional context available."
        )

        raw = self.chat(prompt, temperature=0.3, max_tokens=1500)
        elapsed_ms= int((time.time()- start)*1000)

        clean = raw.strip()
        if clean.startswith("```"):
            clean="\n".join(clean.split("\n")[1:])
        if clean.endswith("```"):
            clean = "\n".join(clean.split("\n")[:-1])
        result= json.loads(clean)
        result["processing_time_ms"]= elapsed_ms
        return result
    
    def generate_session_summary(
            self,
            job_title: str,
            overall_score: float,
            questions_and_answers: list[dict],
    )-> str:
        qa_text= "\n".join(
            [
                f"Q: {qa['question']}\nScore: {qa.get('score', 'N/A')}/10"
                for qa in questions_and_answers
            ]
        )
        prompt=f"""Write a 2-3 sentence encouraging summary for a candidate who just completed 
        a mock interview for {job_title}. Overall score: {overall_score:.1f}/10.
        Questions covered:
        {qa_text}
        Be specific, honest, and motivating."""
        return self.chat(prompt, temperature=0.7, max_tokens=300)
    
llm_service = LLMService()

    
            
