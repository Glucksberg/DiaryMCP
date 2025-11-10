from __future__ import annotations

from typing import Dict


def format_session_summary(session_record: Dict) -> str:
    session = session_record.get("session", {})
    consensus = session_record.get("consensus") or {}
    metadata = session.get("metadata", {})
    narrative = consensus.get("narrative", {}) or session.get("narrative", {})

    parts = [
        f"📌 Sessão {session.get('session_hash', '')}",
        f"Projeto: {metadata.get('project', 'desconhecido')} ({metadata.get('branch', '-')})",
        f"Capturada em: {metadata.get('timestamp', '-')}",
    ]

    if narrative.get("technical"):
        parts.append("\n🛠️ Técnica:\n" + narrative["technical"])
    if narrative.get("personal"):
        parts.append("\n💬 Pessoal:\n" + narrative["personal"])

    recommendations = consensus.get("recommendations", [])
    if recommendations:
        rec = recommendations[0]
        parts.append(
            "\n✅ Recomendações:\n"
            f"- ({rec.get('priority', 'medium')}) {rec.get('action', '')}: {rec.get('benefit', '')}"
        )

    return "\n".join(part for part in parts if part)
