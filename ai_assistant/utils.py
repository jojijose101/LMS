from courses.utils import can_student_access_course


def can_student_access_agent(user, agent):
    course = agent.course

    if not agent.is_active:
        return False

    return can_student_access_course(user, course)


def build_agent_context(agent, limit=5):
    documents = agent.documents.filter(
        is_active=True,
        processing_status='processed'
    ).order_by('-created_at')[:limit]

    context_parts = []

    for doc in documents:
        text = doc.extracted_text or doc.raw_text or ""
        if text:
            context_parts.append(f"Document: {doc.title}\n{text[:5000]}")

    return "\n\n".join(context_parts)