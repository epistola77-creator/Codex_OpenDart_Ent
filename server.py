import os
from typing import Any, Dict, Optional

import httpx
from mcp.server.fastmcp import FastMCP

DART_BASE_URL = "https://opendart.fss.or.kr/api"
DEFAULT_TIMEOUT = float(os.getenv("DART_TIMEOUT_SECONDS", "20"))

mcp = FastMCP(
    name="opendart-mcp-server",
    instructions=(
        "Tools for querying Korea OpenDART disclosures and company information. "
        "All dates use YYYYMMDD format."
    ),
)


def _get_api_key() -> str:
    api_key = os.getenv("DART_API_KEY")
    if not api_key:
        raise ValueError("DART_API_KEY environment variable is required")
    return api_key


def _clean_params(params: Dict[str, Any]) -> Dict[str, Any]:
    return {k: v for k, v in params.items() if v is not None and v != ""}


def _call_dart_api(endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
    api_key = _get_api_key()
    query = _clean_params({"crtfc_key": api_key, **params})
    url = f"{DART_BASE_URL}/{endpoint}.json"

    with httpx.Client(timeout=DEFAULT_TIMEOUT) as client:
        response = client.get(url, params=query)
        response.raise_for_status()
        payload: Dict[str, Any] = response.json()

    status = payload.get("status")
    if status and status != "000":
        return {
            "ok": False,
            "endpoint": endpoint,
            "request": {k: v for k, v in query.items() if k != "crtfc_key"},
            "error": {
                "status": status,
                "message": payload.get("message", "Unknown OpenDART error"),
            },
            "raw": payload,
        }

    return {
        "ok": True,
        "endpoint": endpoint,
        "request": {k: v for k, v in query.items() if k != "crtfc_key"},
        "data": payload,
    }


@mcp.tool()
def get_disclosure_list(
    corp_code: str,
    bgn_de: str,
    end_de: str,
    last_reprt_at: str = "N",
    pblntf_ty: Optional[str] = None,
    pblntf_detail_ty: Optional[str] = None,
    corp_cls: Optional[str] = None,
    sort: str = "date",
    sort_mth: str = "desc",
    page_no: int = 1,
    page_count: int = 20,
) -> Dict[str, Any]:
    """공시 검색 목록을 조회합니다.

    Args:
        corp_code: OpenDART 법인코드(8자리, 예: 00126380)
        bgn_de: 조회 시작일(YYYYMMDD)
        end_de: 조회 종료일(YYYYMMDD)
        last_reprt_at: 최종보고서만 조회 여부(Y/N)
        pblntf_ty: 공시 유형(A/B/C/D/E/F/G/H/I/J)
        pblntf_detail_ty: 공시 상세 유형 코드
        corp_cls: 법인구분(Y/K/N/E)
        sort: 정렬기준(date/crt_tm/rpt)
        sort_mth: 오름차순/내림차순(asc/desc)
        page_no: 페이지 번호
        page_count: 페이지당 건수(1~100)
    """

    return _call_dart_api(
        "list",
        {
            "corp_code": corp_code,
            "bgn_de": bgn_de,
            "end_de": end_de,
            "last_reprt_at": last_reprt_at,
            "pblntf_ty": pblntf_ty,
            "pblntf_detail_ty": pblntf_detail_ty,
            "corp_cls": corp_cls,
            "sort": sort,
            "sort_mth": sort_mth,
            "page_no": page_no,
            "page_count": page_count,
        },
    )


@mcp.tool()
def get_company_overview(corp_code: str) -> Dict[str, Any]:
    """기업 개황 정보를 조회합니다.

    Args:
        corp_code: OpenDART 법인코드(8자리)
    """

    return _call_dart_api("company", {"corp_code": corp_code})


@mcp.tool()
def get_financial_statement(
    corp_code: str,
    bsns_year: str,
    reprt_code: str,
    fs_div: str = "CFS",
) -> Dict[str, Any]:
    """단일회사 주요계정 재무정보를 조회합니다.

    Args:
        corp_code: OpenDART 법인코드(8자리)
        bsns_year: 사업연도(YYYY)
        reprt_code: 보고서 코드(11013=1분기,11012=반기,11014=3분기,11011=사업보고서)
        fs_div: 개별/연결 구분(OFS/CFS)
    """

    return _call_dart_api(
        "fnlttSinglAcnt",
        {
            "corp_code": corp_code,
            "bsns_year": bsns_year,
            "reprt_code": reprt_code,
            "fs_div": fs_div,
        },
    )


if __name__ == "__main__":
    transport = os.getenv("MCP_TRANSPORT", "streamable-http")
    host = os.getenv("MCP_HOST", "0.0.0.0")
    port = int(os.getenv("MCP_PORT", "8000"))

    if transport == "stdio":
        mcp.run(transport="stdio")
    else:
        mcp.run(transport="streamable-http", host=host, port=port)
