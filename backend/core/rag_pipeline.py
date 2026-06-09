import os
import google.generativeai as genai
from backend.core.intent import parse_intent
from backend.database.vector_store import VectorStore

class RAGPipeline:
    def __init__(self):
        self.vector_store = VectorStore()
        
        # --- Multi-tier LLM Setup ---
        # Tier 1: Gemini
        self.gemini_key = os.environ.get("GEMINI_API_KEY")
        self.gemini_model = None
        if self.gemini_key:
            genai.configure(api_key=self.gemini_key)
            self.gemini_model = genai.GenerativeModel('gemini-2.5-flash')
        
        # Tier 2: Groq (fallback)
        self.groq_key = os.environ.get("GROQ_API_KEY")
        self.groq_client = None
        if self.groq_key:
            try:
                from groq import Groq
                self.groq_client = Groq(api_key=self.groq_key)
            except ImportError:
                print("groq package not installed. Groq fallback disabled.")
        
        # Track which provider is active
        self.active_provider = "gemini" if self.gemini_model else ("groq" if self.groq_client else "local")
        print(f"LLM Provider initialized: Primary={('Gemini' if self.gemini_model else 'None')}, Fallback={('Groq' if self.groq_client else 'None')}")

    def _build_prompt(self, context, user_query):
        return f"""
You are a highly accurate Project Intelligence Assistant.
Answer the user's query using strictly the context provided below. 
If the context does not contain the answer, say "I don't have enough information to answer that." Do not hallucinate.

When returning project details, you MUST format them as a hierarchical, nested bulleted list to mirror our Mind Map structure. Use this exact formatting for each project:

- **[Project ID]: [Project Name]**
  - **Problem Node**: [Business problem and context]
  - **Solution Node**: [Technical approach]
  - **Tech Stack Node**: [Full list of tools used]
  - **Logistics Node**: Domain: [Domain] | Team: [Team Size] | Duration: [Duration]
  - **Outcome Node**: [Key metrics, ROI, and cost savings]

Context:
{context}

User Query: {user_query}
"""

    def _call_gemini(self, prompt):
        """Tier 1: Call Gemini API. Returns (answer, token_info) or raises on failure."""
        response = self.gemini_model.generate_content(prompt)
        answer = response.text
        token_info = ""
        try:
            usage = response.usage_metadata
            token_info = f"\n\n*(🟢 Gemini | Tokens used: {usage.total_token_count})*"
        except Exception:
            token_info = "\n\n*(🟢 Gemini)*"
        return answer + token_info

    def _call_groq(self, prompt):
        """Tier 2: Call Groq API. Returns answer or raises on failure."""
        chat_completion = self.groq_client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.3-70b-versatile",
        )
        answer = chat_completion.choices[0].message.content
        token_info = ""
        try:
            usage = chat_completion.usage
            token_info = f"\n\n*(🟡 Groq/Llama-3.3 | Tokens used: {usage.total_tokens})*"
        except Exception:
            token_info = "\n\n*(🟡 Groq/Llama-3.3)*"
        return answer + token_info

    def query(self, user_query: str):
        semantic_query, filters, tech_keywords = parse_intent(user_query)
        
        # Retrieve from ChromaDB
        results = self.vector_store.search(semantic_query, filters, top_k=100)
        
        if not results or not results['documents'] or len(results['documents'][0]) == 0:
            return {
                "answer": "I could not find any projects matching those exact constraints. Please try adjusting your filters (e.g., domain, team size).",
                "sources": []
            }

        all_docs = results['documents'][0]
        all_metas = results['metadatas'][0]
        
        # Manually filter by tech keywords
        filtered_docs = []
        filtered_metas = []
        
        for doc, meta in zip(all_docs, all_metas):
            doc_lower = doc.lower()
            if all(tech in doc_lower for tech in tech_keywords):
                filtered_docs.append(doc)
                filtered_metas.append(meta)
                
        # Take the top 3 that passed the filter
        retrieved_docs = filtered_docs[:3]
        retrieved_metadatas = filtered_metas[:3]
        
        if not retrieved_docs:
            return {
                "answer": "I could not find any projects matching those exact constraints. Please try adjusting your filters (e.g., domain, technologies).",
                "sources": []
            }
        
        context = ""
        for i, (doc, meta) in enumerate(zip(retrieved_docs, retrieved_metadatas)):
            context += f"\n--- Project {i+1} ---\n"
            context += f"ID: {meta['id']}\nName: {meta['name']}\n"
            context += f"Domain: {meta['domain']}\nTeam Size: {meta['team_size']}\nDuration: {meta['duration']} months\n"
            context += f"Technologies: {meta['technologies']}\n"
            context += f"Problem: {meta.get('problem', 'N/A')}\nSolution: {meta.get('solution', 'N/A')}\nOutcomes: {meta.get('outcomes', 'N/A')}\n"
            context += f"Content: {doc}\n"
            context += f"Slides: {meta.get('slides', '')}\n"

        prompt = self._build_prompt(context, user_query)

        # --- Multi-tier LLM call with automatic failover ---
        answer = None
        
        # Tier 1: Try Gemini
        if self.gemini_model:
            try:
                answer = self._call_gemini(prompt)
                print("[OK] Response from Gemini")
            except Exception as e:
                print(f"[WARN] Gemini failed: {e}")
                answer = None
        
        # Tier 2: If Gemini failed or unavailable, try Groq
        if answer is None and self.groq_client:
            try:
                answer = self._call_groq(prompt)
                print("[OK] Response from Groq (fallback)")
            except Exception as e:
                print(f"[WARN] Groq also failed: {e}")
                answer = None
        
        # Tier 3: Local structured fallback
        if answer is None:
            print("[WARN] All LLM providers failed. Using local fallback.")
            answer = self._fallback_answer(retrieved_metadatas)
            
        return {
            "answer": answer,
            "sources": retrieved_metadatas
        }

    def _fallback_answer(self, metadatas):
        answer = "Here are the top matching projects based on your query:\n\n"
        for meta in metadatas:
            answer += f"- **{meta['id']}: {meta['name']}**\n"
            answer += f"  - **Problem Node**: {meta.get('problem', 'N/A')}\n"
            answer += f"  - **Solution Node**: {meta.get('solution', 'N/A')}\n"
            answer += f"  - **Tech Stack Node**: {meta['technologies']}\n"
            answer += f"  - **Logistics Node**: Domain: {meta['domain']} | Team: {meta['team_size']} | Duration: {meta['duration']} months\n"
            answer += f"  - **Outcome Node**: {meta.get('outcomes', 'N/A')}\n\n"
        answer += "\n*(🔴 Local Fallback — All LLM providers exhausted)*"
        return answer
