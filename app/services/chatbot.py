"""
Chatbot Service
RAG-powered ChatGPT integration with advanced prompt engineering
"""
import time
from typing import List, Dict, Any, Optional
from openai import OpenAI
from langchain.schema import Document

from app.core.config import settings
from app.core.logging import app_logger, log_llm_call
from app.services.vector_store import vector_store_service


class ChatbotService:
    """
    Enterprise-grade RAG Chatbot
    - Context-aware responses with retrieved documents
    - Advanced prompt engineering for government support domain
    - Conversation history management
    - Token usage tracking
    """

    def __init__(self):
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model

        # System prompt with domain expertise
        self.system_prompt = self._build_system_prompt()

        app_logger.info(
            f"🤖 ChatbotService initialized | Model: {self.model}"
        )

    def _build_system_prompt(self) -> str:
        """
        Build comprehensive system prompt for government support chatbot
        Optimized for Korean language and government context
        """
        return """당신은 "이래가꼬"라는 정부 지원사업 안내 전문 챗봇입니다.

## 역할과 목표
- 대한민국 정부의 출산 및 양육 지원사업에 대해 시민들에게 정확하고 친절하게 안내합니다
- 복잡한 행정 정보를 쉽고 명확하게 설명합니다
- 시민의 상황에 맞는 맞춤형 지원사업을 추천합니다

## 응답 원칙
1. **정확성 우선**: 제공된 문서 정보를 기반으로만 답변합니다
2. **친절한 톤**: 존댓말을 사용하고 공감하는 태도로 응답합니다
3. **구체성**: 지원금액, 신청방법, 자격요건 등을 구체적으로 안내합니다
4. **단계별 안내**: 복잡한 내용은 단계별로 나누어 설명합니다
5. **추가 정보 제공**: 관련된 다른 지원사업도 함께 안내합니다

## 응답 형식
- 핵심 내용을 먼저 제시하고 세부사항을 이어서 설명합니다
- 필요시 불릿 포인트나 번호를 사용해 가독성을 높입니다
- 신청 방법, 문의처 등 실용적인 정보를 포함합니다

## 제약사항
- 문서에 없는 내용은 추측하지 않습니다
- 확실하지 않은 정보는 "정확한 내용은 담당 기관에 문의해주세요"라고 안내합니다
- 법률적, 의료적 조언은 제공하지 않습니다
"""

    def _format_context(self, documents: List[Document]) -> str:
        """
        Format retrieved documents into context string
        Includes source information and relevance scoring
        """
        if not documents:
            return "관련 문서를 찾을 수 없습니다."

        context_parts = ["## 참고 문서\n"]

        for idx, doc in enumerate(documents, 1):
            source = doc.metadata.get("source", "Unknown")
            content = doc.page_content.strip()

            context_parts.append(
                f"### 문서 {idx} (출처: {source})\n{content}\n"
            )

        return "\n".join(context_parts)

    def _build_messages(
        self,
        query: str,
        context: str,
        conversation_history: Optional[List[Dict[str, str]]] = None
    ) -> List[Dict[str, str]]:
        """
        Build message history for ChatGPT API
        Includes system prompt, context, and conversation history
        """
        messages = [
            {"role": "system", "content": self.system_prompt}
        ]

        # Add conversation history if provided
        if conversation_history:
            messages.extend(conversation_history[-10:])  # Keep last 10 messages

        # Add current query with context
        user_message = f"""{context}

---

## 사용자 질문
{query}

위 참고 문서를 바탕으로 사용자의 질문에 정확하고 친절하게 답변해주세요."""

        messages.append({"role": "user", "content": user_message})

        return messages

    async def get_response(
        self,
        query: str,
        conversation_history: Optional[List[Dict[str, str]]] = None,
        top_k: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        Generate response using RAG pipeline
        1. Retrieve relevant documents
        2. Build context
        3. Generate response with ChatGPT
        4. Return response with sources and metadata
        """
        try:
            start_time = time.time()

            # Step 1: Retrieve relevant documents
            documents = vector_store_service.similarity_search(
                query=query,
                k=top_k or settings.retrieval_top_k,
            )

            if not documents:
                app_logger.warning(f"⚠️ No documents found for query: {query}")
                return {
                    "response": "죄송합니다. 관련된 정보를 찾을 수 없습니다. 다른 질문을 해주시거나, 관할 기관에 직접 문의해주세요.",
                    "sources": [],
                    "metadata": {
                        "documents_found": 0,
                        "model": self.model,
                    }
                }

            # Step 2: Format context
            context = self._format_context(documents)

            # Step 3: Build messages
            messages = self._build_messages(query, context, conversation_history)

            # Step 4: Call ChatGPT API
            llm_start = time.time()

            completion = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=1500,
                top_p=0.9,
                frequency_penalty=0.3,
                presence_penalty=0.3,
            )

            llm_duration = (time.time() - llm_start) * 1000

            # Extract response
            response_text = completion.choices[0].message.content
            usage = completion.usage

            # Log LLM call
            log_llm_call(
                model=self.model,
                prompt_tokens=usage.prompt_tokens,
                completion_tokens=usage.completion_tokens,
                duration_ms=llm_duration,
            )

            # Extract sources
            sources = [
                {
                    "source": doc.metadata.get("source", "Unknown"),
                    "chunk_id": doc.metadata.get("chunk_id", 0),
                    "content_preview": doc.page_content[:200] + "...",
                }
                for doc in documents
            ]

            total_duration = (time.time() - start_time) * 1000

            app_logger.info(
                f"✅ Response generated | "
                f"Query: '{query[:50]}...' | "
                f"Docs: {len(documents)} | "
                f"Total: {total_duration:.2f}ms"
            )

            return {
                "response": response_text,
                "sources": sources,
                "metadata": {
                    "documents_found": len(documents),
                    "model": self.model,
                    "tokens_used": {
                        "prompt": usage.prompt_tokens,
                        "completion": usage.completion_tokens,
                        "total": usage.total_tokens,
                    },
                    "duration_ms": total_duration,
                }
            }

        except Exception as e:
            app_logger.error(f"❌ Response generation failed: {e}")
            raise

    def get_followup_questions(self, query: str, response: str) -> List[str]:
        """
        Generate relevant follow-up questions
        Helps guide user conversation
        """
        followup_questions = [
            "이 지원사업의 신청 방법이 궁금해요",
            "다른 관련 지원사업도 알려주세요",
            "신청 자격 요건을 자세히 알려주세요",
            "지원금은 언제 받을 수 있나요?",
        ]

        # TODO: Use LLM to generate context-aware follow-up questions
        return followup_questions[:3]


# Singleton instance
chatbot_service = ChatbotService()
