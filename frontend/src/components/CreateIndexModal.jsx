import React from "react";

export default function CreateIndexModal({ visible, indexName, setIndexName, onCancel, onCreate, creating }) {
  if (!visible) return null;

  return (
    <div className="modal-bg">
      <div className="modal">
        <h3>Create Index</h3>

        <input
          className="input"
          placeholder="Enter index name"
          value={indexName}
          onChange={(e) => setIndexName(e.target.value)}
        />

        <div className="modal-actions">
          <button className="btn-outline" onClick={onCancel}>
            Cancel
          </button>
          <button className="btn" onClick={onCreate} disabled={creating}>
            {creating ? "..." : "Create"}
          </button>
        </div>
      </div>
    </div>
  );
}
