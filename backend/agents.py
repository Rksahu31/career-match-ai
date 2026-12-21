"""LangGraph workflow for candidate analysis and recommendations."""
from functools import lru_cache
from typing import TypedDict

from .core import analyze_resume, recommend, roadmap


class State(TypedDict, total=False):
    resume_text: str
    confirmed_skills: list[str] | None
    top_k: int
    category: str | None
    location: str | None
    retrieval_mode: str
    jobs: list[dict] | None
    profile: dict
    matches: list[dict]
    gaps: list[str]
    learning_plan: list[dict]
    agent_advice: str


@lru_cache(maxsize=1)
def build_graph():
    from langgraph.graph import StateGraph, START, END

    def resume_analysis(state: State):
        return {"profile": analyze_resume(state["resume_text"], state.get("confirmed_skills"))}

    def job_discovery(state: State):
        result = recommend(state["resume_text"], jobs=state.get("jobs"), confirmed_skills=state.get("confirmed_skills"),
                           top_k=state.get("top_k", 10), category=state.get("category"),
                           location=state.get("location"), retrieval_mode=state.get("retrieval_mode", "auto"))
        return {"profile": result["profile"], "matches": result["matches"],
                "retrieval_mode": result["retrieval_mode"]}

    def skill_gap(state: State):
        return {"gaps": sorted({skill for match in state.get("matches", [])[:3]
                                for skill in match["missing_required"]})}

    def learning_plan(state: State):
        return {"learning_plan": roadmap(state["matches"][0]) if state.get("matches") else []}

    def advisor(state: State):
        if not state.get("matches"):
            return {"agent_advice": "No matching jobs were found for these filters."}
        top = state["matches"][0]
        gaps = top["missing_required"]
        return {"agent_advice": f"Your closest role is {top['job']['title']}. " +
                ("Focus on " + ", ".join(gaps[:3]) + "." if gaps else "Its required skills are covered by your profile.")}

    graph = StateGraph(State)
    graph.add_node("resume_analysis", resume_analysis)
    graph.add_node("job_discovery", job_discovery)
    graph.add_node("skill_gap", skill_gap)
    graph.add_node("learning_plan", learning_plan)
    graph.add_node("advisor", advisor)
    graph.add_edge(START, "resume_analysis")
    graph.add_edge("resume_analysis", "job_discovery")
    graph.add_edge("job_discovery", "skill_gap")
    graph.add_edge("skill_gap", "learning_plan")
    graph.add_edge("learning_plan", "advisor")
    graph.add_edge("advisor", END)
    return graph.compile()


def run_workflow(resume_text, confirmed_skills=None, top_k=10, category=None, location=None, retrieval_mode="auto", jobs=None):
    try:
        state = build_graph().invoke({"resume_text": resume_text, "confirmed_skills": confirmed_skills,
                                      "top_k": top_k, "category": category, "location": location,
                                      "retrieval_mode": retrieval_mode, "jobs": jobs})
        return {key: state[key] for key in ("profile", "matches", "retrieval_mode", "gaps", "learning_plan", "agent_advice")}
    except ImportError:
        result = recommend(resume_text, jobs=jobs, confirmed_skills=confirmed_skills, top_k=top_k,
                           category=category, location=location, retrieval_mode=retrieval_mode)
        matches = result["matches"]
        result["gaps"] = sorted({skill for match in matches[:3] for skill in match["missing_required"]})
        result["learning_plan"] = roadmap(matches[0]) if matches else []
        if matches:
            top = matches[0]
            gaps = top["missing_required"]
            result["agent_advice"] = f"Your closest role is {top['job']['title']}. " + (
                "Focus on " + ", ".join(gaps[:3]) + "." if gaps else
                "Its required skills are covered by your profile.")
        else:
            result["agent_advice"] = "No matching jobs were found for these filters."
        return result
