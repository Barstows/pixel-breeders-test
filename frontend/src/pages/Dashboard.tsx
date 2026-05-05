import { useEffect, useState } from "react";

import api from "../services/api";

type FileItem = {
  id: number;
  original_name: string;
  mime_type: string;
  size: number;
  created_at: string;
};

export default function Dashboard() {
  // FILE STATE
  // Stores the authenticated user's files returned by the backend.
  const [files, setFiles] = useState<FileItem[]>([]);

  // UPLOAD STATE
  // Controls the selected file, loading feedback, and user messages.
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [message, setMessage] = useState("");

  // IMAGE PREVIEW STATE
  // Maps file IDs to temporary blob URLs used by <img>.
  const [previewUrls, setPreviewUrls] = useState<Record<number, string>>({});

  async function loadFiles() {
    try {
      const response = await api.get("/files/");
      setFiles(response.data);
    } catch (error) {
      console.error(error);
    }
  }

  async function loadPreview(fileId: number) {
    try {
      // AUTHENTICATED IMAGE PREVIEW
      // <img src="..."> cannot send Authorization headers directly.
      // Therefore, the image is fetched with Axios as a blob using the JWT token.
      const response = await api.get(`/files/${fileId}/preview`, {
        responseType: "blob",
      });

      const url = URL.createObjectURL(response.data);

      setPreviewUrls((prev) => ({
        ...prev,
        [fileId]: url,
      }));
    } catch (error) {
      console.error("Preview failed", error);
    }
  }

  useEffect(() => {
    loadFiles();
  }, []);

  useEffect(() => {
    // LOAD PREVIEWS FOR IMAGE FILES
    // Only image files receive a preview request.
    files.forEach((file) => {
      if (file.mime_type.startsWith("image/") && !previewUrls[file.id]) {
        loadPreview(file.id);
      }
    });
  }, [files]);

  function formatFileSize(size: number) {
    if (size < 1024) {
      return `${size} bytes`;
    }

    if (size < 1024 * 1024) {
      return `${(size / 1024).toFixed(2)} KB`;
    }

    return `${(size / (1024 * 1024)).toFixed(2)} MB`;
  }

  async function handleUpload(e: React.FormEvent) {
    e.preventDefault();

    if (!selectedFile) return;

    const formData = new FormData();
    formData.append("file", selectedFile);

    try {
      // UPLOAD FEEDBACK
      // Shows progress and disables the upload button while the request is running.
      setUploading(true);
      setMessage("Uploading...");

      await api.post("/files/upload", formData, {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      });

      setMessage("Upload successful");
      setSelectedFile(null);
      loadFiles();
    } catch (error: any) {
      // API ERROR FEEDBACK
      // Displays backend validation errors such as invalid type or file too large.
      setMessage(error.response?.data?.detail || "Upload failed");
    } finally {
      setUploading(false);
    }
  }

  async function handleDelete(id: number) {
    try {
      await api.delete(`/files/${id}`);
      loadFiles();
    } catch {
      alert("Delete failed");
    }
  }

  async function downloadFile(id: number, filename: string) {
    try {
      // AUTHENTICATED DOWNLOAD
      // The file is downloaded as a blob so Axios can send the JWT token.
      const response = await api.get(`/files/${id}/download`, {
        responseType: "blob",
      });

      const url = window.URL.createObjectURL(new Blob([response.data]));

      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", filename);

      document.body.appendChild(link);
      link.click();
      link.remove();
    } catch {
      alert("Download failed");
    }
  }

  async function shareFile(id: number) {
    try {
      // TEMPORARY SHARE LINK
      // The backend creates a public link with expiration and returns its URL.
      const response = await api.post(`/files/${id}/share`);

      const shareUrl = response.data.share_url;

      await navigator.clipboard.writeText(shareUrl);

      setMessage(
        `Share link copied: ${shareUrl}. It expires in ${response.data.expires_in_minutes} minutes.`
      );
    } catch (error: any) {
      setMessage(
        error.response?.data?.detail || "Failed to generate share link"
      );
    }
  }

  function handleLogout() {
    localStorage.removeItem("token");
    window.location.href = "/login";
  }

  return (
    <div style={{ padding: 20 }}>
      <h1>Dashboard</h1>

      <button onClick={handleLogout}>Logout</button>

      <form onSubmit={handleUpload} style={{ marginTop: 20 }}>
        <input
          type="file"
          accept=".txt,.png,.jpg,.jpeg,.pdf"
          onChange={(e) => setSelectedFile(e.target.files?.[0] || null)}
        />

        <button type="submit" disabled={uploading} style={{ marginLeft: 10 }}>
          {uploading ? "Uploading..." : "Upload"}
        </button>
      </form>

      {message && <p style={{ marginTop: 10 }}>{message}</p>}

      <h2>My Files</h2>

      <ul>
        {files.map((file) => (
          <li key={file.id} style={{ marginBottom: 20 }}>
            <strong>{file.original_name}</strong>
            <br />

            Size: {formatFileSize(file.size)}
            <br />

            Upload date: {new Date(file.created_at).toLocaleString()}
            <br />

            {file.mime_type.startsWith("image/") && previewUrls[file.id] && (
              <div style={{ marginTop: 10 }}>
                <img
                  src={previewUrls[file.id]}
                  alt={file.original_name}
                  style={{
                    maxWidth: 200,
                    maxHeight: 200,
                    border: "1px solid #ccc",
                    borderRadius: 8,
                  }}
                />
              </div>
            )}

            <button
              onClick={() => downloadFile(file.id, file.original_name)}
            >
              Download
            </button>

            <button
              onClick={() => shareFile(file.id)}
              style={{ marginLeft: 10 }}
            >
              Share
            </button>

            <button
              onClick={() => handleDelete(file.id)}
              style={{ marginLeft: 10 }}
            >
              Delete
            </button>
          </li>
        ))}
      </ul>
    </div>
  );
}