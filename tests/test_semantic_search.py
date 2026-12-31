import asyncio
from unittest.mock import AsyncMock

from app.knowledge import long_memory, memory_manager, semantic_search


def _initialize_test_database(monkeypatch, tmp_path):
    monkeypatch.setattr(
        long_memory,
        "DATABASE_PATH",
        tmp_path / "memory.db"
    )
    long_memory.initialize_memory_database()


def test_semantic_search_ranks_memories_by_cosine_similarity(
    monkeypatch,
    tmp_path
):
    _initialize_test_database(monkeypatch, tmp_path)
    session_id = "semantic-search-test"
    long_memory.save_long_term_memory(
        session_id, "user", "matching", embedding=[1.0, 0.0]
    )
    long_memory.save_long_term_memory(
        session_id, "assistant", "unrelated", embedding=[0.0, 1.0]
    )
    long_memory.save_long_term_memory(
        session_id, "user", "opposite", embedding=[-1.0, 0.0]
    )

    async def create_query_embedding(query):
        assert query == "matching query"
        return [1.0, 0.0]

    monkeypatch.setattr(
        semantic_search,
        "create_embedding",
        create_query_embedding
    )

    results = asyncio.run(
        semantic_search.search_semantic_memory(
            session_id,
            "matching query",
            top_k=2
        )
    )

    assert [memory["content"] for memory in results] == [
        "matching",
        "unrelated"
    ]
    assert results[0]["similarity"] == 1.0
    assert "embedding" not in results[0]


def test_semantic_search_skips_embedding_call_when_session_has_no_vectors(
    monkeypatch,
    tmp_path
):
    _initialize_test_database(monkeypatch, tmp_path)

    async def unexpected_embedding_call(query):
        raise AssertionError(
            f"Embedding should not be requested without memories: {query}"
        )

    monkeypatch.setattr(
        semantic_search,
        "create_embedding",
        unexpected_embedding_call
    )

    results = asyncio.run(
        semantic_search.search_semantic_memory("empty-session", "query")
    )

    assert results == []


def test_remember_message_with_embedding_persists_vector(
    monkeypatch,
    tmp_path
):
    _initialize_test_database(monkeypatch, tmp_path)

    async def create_message_embedding(content):
        assert content == "remember this"
        return [0.25, 0.75]

    monkeypatch.setattr(
        memory_manager,
        "create_embedding",
        create_message_embedding
    )

    result = asyncio.run(
        memory_manager.remember_message_with_embedding(
            "embedding-save-test",
            "user",
            "remember this"
        )
    )

    saved_memories = long_memory.get_all_embedded_memories(
        "embedding-save-test"
    )
    assert result["embedding_created"] is True
    assert saved_memories[0]["embedding"] == [0.25, 0.75]
    assert saved_memories[0]["content"] == "remember this"


def test_semantic_search_rejects_empty_query_without_embedding(
    monkeypatch,
    tmp_path
):
    _initialize_test_database(monkeypatch, tmp_path)

    async def unexpected_embedding_call(query):
        raise AssertionError(
            f"Embedding should not be requested for empty input: {query}"
        )

    monkeypatch.setattr(
        semantic_search,
        "create_embedding",
        unexpected_embedding_call
    )

    try:
        asyncio.run(
            semantic_search.search_semantic_memory("session", "  ")
        )
    except ValueError as error:
        assert str(error) == "Search query cannot be empty."
    else:
        raise AssertionError("Expected empty query to be rejected")


def test_chat_memory_uses_semantic_results_and_saves_both_messages(
    monkeypatch,
    tmp_path
):
    _initialize_test_database(monkeypatch, tmp_path)
    from app import main

    current_message = {"role": "user", "content": "tell me more"}
    def build_context(session_id, message):
        assert session_id == "route-test"
        assert message == "tell me more"
        return [
            {"role": "system", "content": "instructions"},
            {"role": "user", "content": "old message"},
            current_message
        ]

    monkeypatch.setattr(main, "build_conversation_context", build_context)
    monkeypatch.setattr(
        main,
        "search_semantic_memory",
        AsyncMock(return_value=[
            {
                "role": "user",
                "content": "old message"
            },
            {
                "role": "assistant",
                "content": "relevant answer"
            }
        ])
    )
    generate_response = AsyncMock(return_value="new answer")
    monkeypatch.setattr(
        main,
        "generate_response_with_context",
        generate_response
    )
    save_message = AsyncMock(return_value={})
    monkeypatch.setattr(
        main,
        "remember_message_with_embedding",
        save_message
    )

    response = asyncio.run(
        main.chat_with_memory(
            main.MemoryChatRequest(
                session_id="route-test",
                message="tell me more"
            )
        )
    )

    supplied_context = generate_response.await_args.args[0]
    assert supplied_context == [
        {"role": "system", "content": "instructions"},
        {"role": "user", "content": "old message"},
        {"role": "assistant", "content": "relevant answer"},
        current_message
    ]
    assert response["agent_response"] == "new answer"
    assert save_message.await_args_list[0].args == (
        "route-test",
        "user",
        "tell me more"
    )
    assert save_message.await_args_list[1].args == (
        "route-test",
        "assistant",
        "new answer"
    )


def test_semantic_search_api_returns_ranked_results(monkeypatch):
    from app import main

    expected_results = [{"role": "user", "content": "remembered"}]
    search = AsyncMock(return_value=expected_results)
    monkeypatch.setattr(main, "search_semantic_memory", search)

    response = asyncio.run(
        main.semantic_memory_search(
            main.SemanticSearchRequest(
                session_id="api-test",
                query="remembered",
                top_k=3
            )
        )
    )

    search.assert_awaited_once_with(
        session_id="api-test",
        query="remembered",
        top_k=3
    )
    assert response == {
        "success": True,
        "query": "remembered",
        "total_results": 1,
        "results": expected_results
    }


def test_semantic_search_api_maps_invalid_input_to_bad_request(monkeypatch):
    from fastapi import HTTPException
    from app import main

    async def invalid_search(**_kwargs):
        raise ValueError("Search query cannot be empty.")

    monkeypatch.setattr(main, "search_semantic_memory", invalid_search)

    try:
        asyncio.run(
            main.semantic_memory_search(
                main.SemanticSearchRequest(
                    session_id="api-test",
                    query=" "
                )
            )
        )
    except HTTPException as error:
        assert error.status_code == 400
        assert error.detail == "Search query cannot be empty."
    else:
        raise AssertionError("Expected HTTP 400 for invalid search input")
