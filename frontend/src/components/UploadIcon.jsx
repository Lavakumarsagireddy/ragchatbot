import React from "react";

export default function UploadIcon({ onChange, disabled, uploading, uploaded }) {
  return (
    <label
      className={`upload-icon ${uploaded ? "disabled" : ""}`}
      title={uploaded ? "Uploaded" : "Upload file"}
    >
      <input
        style={{ display: "none" }}
        type="file"
        onChange={onChange}
        disabled={disabled}
      />
      {uploading ? <div className="loader small"></div> : uploaded ? "📁" : "📎"}
    </label>
  );
}
