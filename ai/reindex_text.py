"""Embed saved text again after switching to another embedding model.

Existing IDs and metadata are kept, earlier collections are left untouched, and
excerpts that are already indexed are skipped, so the command is safe to repeat.
"""
BATCH = 50


def reindex() -> int:
    """Return the number of excerpts that were embedded again."""
    from ai.utils.vector_store import vector_store

    pending = list(vector_store.pending_text().items())
    for start in range(0, len(pending), BATCH):
        batch = pending[start:start + BATCH]
        vector_store.add_documents(
            texts=[text for _, (_, text) in batch],
            metadatas=[metadata for _, (metadata, _) in batch],
            ids=[record_id for record_id, _ in batch],
        )
    return len(pending)


if __name__ == "__main__":
    print(f"Indexed {reindex()} excerpts.")
