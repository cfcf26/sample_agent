import streamlit as st
import asyncio
import os
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

# Streamlit 앱 제목 설정
st.title("🤖 지능형 검색 Agent")
st.markdown("**DuckDuckGo Search + Context7을 활용한 종합 정보 검색 Agent**")

# 사이드바에 설정 옵션
st.sidebar.header("⚙️ 검색 소스")
search_sources = st.sidebar.multiselect(
    "검색할 소스를 선택하세요:",
    ["🔍 DuckDuckGo Search", "📚 Context7 문서"],
    default=["🔍 DuckDuckGo Search", "📚 Context7 문서"],
    help="하나 이상의 검색 소스를 선택하세요"
)

st.sidebar.markdown("---")
st.sidebar.markdown("**💡 사용 팁:**")
st.sidebar.markdown("- DuckDuckGo: 최신 웹 정보 검색")
st.sidebar.markdown("- Context7: 개발 문서 및 라이브러리 정보")

# 메인 인터페이스
st.header("💬 무엇이든 물어보세요!")

# 사용자 질문 폼
with st.form("question_form"):
    user_question = st.text_area(
        "질문을 입력하세요:",
        placeholder="예: Python에서 pandas DataFrame을 어떻게 만드나요?\n최근 OpenAI API 업데이트 내용은 무엇인가요?",
        height=100
    )
    
    submitted = st.form_submit_button("🚀 검색하여 답변받기", use_container_width=True)

# MCP 클라이언트 함수들
async def search_with_ddg(query: str):
    """DuckDuckGo Search MCP 서버를 통한 웹 검색"""
    try:
        server_params = StdioServerParameters(
            command="uvx",
            args=["duckduckgo-mcp-server"]
        )
        
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                
                # 사용 가능한 도구 확인
                tools = await session.list_tools()
                tool_names = [tool.name for tool in tools.tools]
                
                results = {"source": "DuckDuckGo", "tool_names": tool_names}
                
                # 웹 검색 수행 (도구 이름은 실제 서버에 따라 다를 수 있음)
                search_tool = None
                for tool_name in ["search", "web_search", "ddg_search"]:
                    if tool_name in tool_names:
                        search_tool = tool_name
                        break
                
                if search_tool:
                    search_result = await session.call_tool(search_tool, {"query": query})
                    results["content"] = search_result.content[0].text if search_result.content else "검색 결과 없음"
                else:
                    results["content"] = f"사용 가능한 검색 도구: {tool_names}"
                
                return results
                
    except Exception as e:
        return {"source": "DuckDuckGo", "error": str(e)}

async def search_with_context7(query: str):
    """Context7 MCP 서버를 통한 문서 검색"""
    try:
        server_params = StdioServerParameters(
            command="npx",
            args=["-y", "@upstash/context7-mcp"]
        )
        
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                
                tools = await session.list_tools()
                tool_names = [tool.name for tool in tools.tools]
                
                results = {"source": "Context7", "tool_names": tool_names}
                
                # 키워드에서 라이브러리 이름 추출 시도
                keywords = ["python", "pandas", "numpy", "streamlit", "fastapi", "django", "flask", "react", "vue", "javascript", "typescript"]
                library_name = None
                query_lower = query.lower()
                
                for keyword in keywords:
                    if keyword in query_lower:
                        library_name = keyword
                        break
                
                if library_name and "resolve-library-id" in tool_names:
                    # 라이브러리 ID 찾기
                    resolve_result = await session.call_tool("resolve-library-id", {"libraryName": library_name})
                    
                    if resolve_result.content and "get-library-docs" in tool_names:
                        resolve_text = resolve_result.content[0].text
                        
                        # 라이브러리 ID 추출
                        lines = resolve_text.split('\n')
                        library_id = None
                        for line in lines:
                            if "Context7-compatible library ID:" in line:
                                library_id = line.split(": ")[-1].strip()
                                break
                        
                        if library_id:
                            docs_result = await session.call_tool("get-library-docs", {
                                "context7CompatibleLibraryID": library_id,
                                "topic": query
                            })
                            results["content"] = docs_result.content[0].text if docs_result.content else "문서 없음"
                        else:
                            results["content"] = f"'{library_name}' 라이브러리 ID를 찾을 수 없습니다."
                    else:
                        results["content"] = resolve_result.content[0].text if resolve_result.content else "라이브러리 검색 결과 없음"
                else:
                    results["content"] = f"질문에서 라이브러리를 식별할 수 없습니다. 지원되는 키워드: {', '.join(keywords)}"
                
                return results
                
    except Exception as e:
        return {"source": "Context7", "error": str(e)}

async def comprehensive_search(question: str, sources: list):
    """여러 소스에서 종합적으로 검색"""
    tasks = []
    
    if "🔍 DuckDuckGo Search" in sources:
        tasks.append(search_with_ddg(question))
    
    if "📚 Context7 문서" in sources:
        tasks.append(search_with_context7(question))
    
    if tasks:
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return results
    else:
        return []

# 검색 실행 및 결과 표시
if submitted and user_question and search_sources:
    with st.spinner(f"'{user_question[:50]}...' 에 대해 검색 중..."):
        try:
            # 종합 검색 실행
            search_results = asyncio.run(comprehensive_search(user_question, search_sources))
            
            if search_results:
                st.success("✅ 검색 완료!")
                
                # 각 소스별 결과 표시
                for i, result in enumerate(search_results):
                    if isinstance(result, Exception):
                        st.error(f"❌ 검색 중 오류 발생: {str(result)}")
                        continue
                    
                    if "error" in result:
                        st.error(f"❌ {result.get('source', '알 수 없는 소스')} 검색 오류: {result['error']}")
                        continue
                    
                    # 소스별 결과 표시
                    source_name = result.get("source", f"소스 {i+1}")
                    
                    if source_name == "DuckDuckGo":
                        with st.expander(f"🔍 {source_name} 검색 결과", expanded=True):
                            if "content" in result:
                                st.markdown(result["content"])
                            else:
                                st.info("검색 결과가 없습니다.")
                            
                            # 디버그 정보
                            if "tool_names" in result:
                                with st.expander("🔧 사용 가능한 도구들"):
                                    st.json(result["tool_names"])
                    
                    elif source_name == "Context7":
                        with st.expander(f"📚 {source_name} 문서 검색 결과", expanded=True):
                            if "content" in result:
                                st.markdown(result["content"])
                            else:
                                st.info("문서 결과가 없습니다.")
                            
                            # 디버그 정보  
                            if "tool_names" in result:
                                with st.expander("🔧 사용 가능한 도구들"):
                                    st.json(result["tool_names"])
            else:
                st.warning("⚠️ 검색 결과가 없습니다.")
                    
        except Exception as e:
            st.error(f"❌ 예상치 못한 오류가 발생했습니다: {str(e)}")

elif submitted and not user_question:
    st.warning("⚠️ 질문을 입력해주세요.")
elif submitted and not search_sources:
    st.warning("⚠️ 최소한 하나의 검색 소스를 선택해주세요.")

# 정보 섹션
st.markdown("---")
with st.expander("ℹ️ 이 Agent에 대해"):
    st.markdown("""
    ### 🤖 지능형 검색 Agent
    
    이 Streamlit 앱은 **Model Context Protocol (MCP)**를 통해 여러 검색 소스를 활용하여
    사용자의 질문에 대한 종합적인 정보를 제공하는 AI Agent입니다.
    
    **검색 소스:**
    - 🔍 **DuckDuckGo Search**: 최신 웹 정보 및 뉴스 검색
    - 📚 **Context7**: 개발 문서, 라이브러리 레퍼런스, 기술 정보
    
    **주요 기능:**
    - 🎯 다중 소스 동시 검색
    - 📖 실시간 문서 및 웹 정보 수집
    - 🚀 MCP를 통한 표준화된 Agent 통신
    - 🔧 각 소스별 맞춤형 검색 최적화
    
    **사용 예시:**
    - "Python pandas DataFrame 사용법"
    - "최근 OpenAI GPT-4 업데이트"
    - "React Hook 최신 패턴"
    - "FastAPI 인증 구현 방법"
    
    **기술 스택:**
    - **Streamlit**: 사용자 인터페이스
    - **MCP Python SDK**: Model Context Protocol 클라이언트
    - **DuckDuckGo MCP Server**: 웹 검색 서비스
    - **Context7**: 기술 문서 검색 서비스
    """)

# 하단 정보
st.markdown("---")
st.markdown("**🎈 Streamlit + 🔗 MCP + 🔍 DuckDuckGo + 📚 Context7**로 구현된 지능형 검색 Agent")
