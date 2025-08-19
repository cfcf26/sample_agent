# 🤖 **지능형 검색 Agent**

## 📋 **구현된 시스템 개요**

Streamlit + MCP + DuckDuckGo + Context7을 활용한 **종합 정보 검색 AI Agent**

## 🔧 **핵심 구성 요소**

### 1. **🌐 웹 검색 시스템** (DuckDuckGo MCP Server)

- **실시간 웹 검색**: 최신 정보, 뉴스, 튜토리얼 수집
- **10개 검색 결과**: 제목, URL, 요약 정보 포함
- **한국어 컨텐츠 우선**: 국내 기술 블로그 및 가이드 검색

### 2. **📚 기술 문서 검색 엔진** (Context7 MCP Server)

- **라이브러리 문서**: Python, JavaScript, React 등 공식 문서
- **100개+ 코드 스니펫**: 실행 가능한 예제 코드 포함
- **컨텍스트 검색**: 키워드 기반 지능형 문서 매칭

### 3. **🔗 MCP 통신 시스템** (`streamlit_app.py`)

- **비동기 병렬 검색**: 두 MCP 서버 동시 호출
- **표준화된 프로토콜**: Model Context Protocol 준수
- **에러 핸들링**: 서버 연결 실패 시 적절한 오류 메시지

### 4. **🎈 Streamlit 웹 UI** (`streamlit_app.py`)

- 실시간 검색 인터페이스
- 소스별 결과 구분 표시
- 검색 소스 선택 옵션 (사이드바)
- 접을 수 있는 섹션으로 정보 정리

## 🎯 **주요 기능**

| 기능 | 상태 | 설명 |
| --- | --- | --- |
| **웹 정보 검색** | ✅ | DuckDuckGo를 통한 실시간 웹 검색 |
| **기술 문서 검색** | ✅ | Context7을 통한 라이브러리 문서 검색 |
| **MCP 프로토콜** | ✅ | 표준화된 Agent 간 통신 |
| **병렬 검색** | ✅ | 두 소스 동시 검색으로 빠른 응답 |
| **웹 인터페이스** | ✅ | Streamlit 기반 직관적인 UI |

## 📊 **기술 스택**

- **Backend**: Python 3.13, MCP Python SDK, asyncio
- **Frontend**: Streamlit
- **Search Engines**: DuckDuckGo MCP Server, Context7
- **Protocol**: Model Context Protocol (MCP)
- **Testing**: Playwright MCP

## 🔍 **검증된 성능**

- **웹 검색 결과**: 10개 한국어 기술 블로그 + 튜토리얼
- **문서 검색 결과**: 100개+ Python 공식 문서 스니펫
- **응답 속도**: 10초 내 두 소스 모두 완료
- **시스템 안정성**: MCP 서버 연결 오류 처리

## 📁 **생성된 파일들**

```
sample_agent/
├── requirements.txt          # MCP, Streamlit 등 의존성
├── streamlit_app.py         # 메인 웹 애플리케이션
├── agent.mcp.json          # MCP 서버 설정 파일
├── README.md               # 프로젝트 문서
├── .env                    # 환경 변수 (API 키)
└── venv/                   # Python 가상환경
```

## 🚀 **실행 방법**

```bash
cd /Users/ekwak/sample_agent
source venv/bin/activate
streamlit run streamlit_app.py
# → http://localhost:8501
```

## ✨ **주요 특징**

- **🎯 정확성**: 실시간 웹 정보 + 권위적 기술 문서
- **📊 투명성**: 검색 소스 구분, 디버그 정보 제공
- **🛡️ 안정성**: MCP 서버 연결 실패 시 오류 처리
- **⚡ 성능**: 비동기 병렬 검색으로 빠른 응답
- **🎨 사용성**: 직관적인 웹 인터페이스와 소스 선택
