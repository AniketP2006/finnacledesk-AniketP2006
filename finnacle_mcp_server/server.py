"""FinnacleDesk's MCP server, built with FastMCP.

Each @mcp.tool() function becomes a tool the AI model can ask for. The model sees
the tool's name, its description (the docstring) and its inputs (the parameters),
so write the description for the model: what the tool returns, and in what format.
"""

import csv
import json
import logging
from pathlib import Path
from typing import Annotated

from dotenv import load_dotenv
from mcp.server.fastmcp import Context, FastMCP
from pydantic import BaseModel, Field

import handbook_search

load_dotenv()  # this server runs in its own process, so it loads .env itself
logger = logging.getLogger(__name__)

mcp = FastMCP("finnacle")


def asker_id_from(ctx: Context) -> str | None:
    """Who is asking. The desk puts it in the request's _meta; the model never sees it.

    _meta is an object, not a dictionary, so read it with getattr().
    """
    return getattr(ctx.request_context.meta, "asker_id", None)


class SearchHandbookInput(BaseModel):
    """The checked input of search_handbook."""
    question: str = Field(min_length=1, max_length=500)


class GetMyExpenseClaimsInput(BaseModel):
    """The checked input of get_my_expense_claims (which accepts no input)."""
    model_config = {"extra": "forbid"}
    # No fields - this model accepts no properties


@mcp.tool()
def search_handbook(
    question: Annotated[str, Field(min_length=1, max_length=500,
                                   description="The Finance policy question, as plain text of 1 to 500 characters.")],
    ctx: Context,
) -> str:
    """Search the FinWorks Finance Policy handbook.

    Input: question, plain text of 1 to 500 characters, for example "What is the meal limit for Grade 3?".
    Returns: a JSON list of up to 5 passages, best match first. Each passage has rule_id
    (for example FIN-001), title, text, source, and score (0 to 1). Cite rule IDs only from these passages.
    """
    logger.info("search_handbook called by %s", asker_id_from(ctx))
    checked = SearchHandbookInput(question=question)
    return json.dumps(handbook_search.search(checked.question), ensure_ascii=False)


# Module 3a: add the get_my_expense_claims tool below this line.


@mcp.tool()
def get_my_expense_claims(ctx: Context) -> str:
    """Get the expense claims of the employee who is asking.

    Takes no input. Returns a JSON array of the asker's expense claims, sorted by 
    expense_date descending (newest expense first). Each claim has nine fields:
    - claim_id: string, the unique claim identifier (e.g. "EXP-0033")
    - employee_id: string, the employee's ID (e.g. "E017")
    - expense_date: string in YYYY-MM-DD format, when the expense occurred
    - vendor: string, the vendor name
    - category: string, expense category (e.g. "meal", "local_conveyance")
    - amount: number, the amount in rupees (e.g. 4200)
    - status: string, approval status (e.g. "pending", "approved")
    - decided_by: string, who approved it (may be empty)
    - submitted_on: string in YYYY-MM-DD format, when the claim was submitted

    Returns an empty array [] if the asker has no claims.
    """
    # Read who is asking from the request metadata
    asker_id = getattr(ctx.request_context.meta, "asker_id", None)
    logger.info("get_my_expense_claims called by %s", asker_id)
    
    # Reject the call if there is no asker
    if asker_id is None:
        raise ValueError("No asker_id in request metadata")
    
    # Read the expense claims CSV
    claims_file = Path(__file__).parent.parent / "data" / "expense_claims.csv"
    with open(claims_file, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        all_claims = list(reader)
    
    # Filter to only the asker's claims and build claim dictionaries
    claims = []
    for row in all_claims:
        if row["employee_id"] == asker_id:
            claim = {
                "claim_id": row["claim_id"],
                "employee_id": row["employee_id"],
                "expense_date": row["expense_date"],
                "vendor": row["vendor"],
                "category": row["category"],
                "amount": int(row["amount"]),
                "status": row["status"],
                "decided_by": row["decided_by"],
                "submitted_on": row["submitted_on"]
            }
            claims.append(claim)
    
    # Sort by expense_date descending (newest first)
    claims.sort(key=lambda c: c["expense_date"], reverse=True)
    
    return json.dumps(claims, ensure_ascii=False)
