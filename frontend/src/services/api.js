import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000/api";

const client = axios.create({ baseURL: API_BASE_URL });

export async function analyze({ resumeText, resumeFile, jdText }) {
  const form = new FormData();
  form.append("jd_text", jdText);
  if (resumeFile) {
    form.append("resume_file", resumeFile);
  } else {
    form.append("resume_text", resumeText);
  }
  const { data } = await client.post("/analyze", form, {
    headers: { "Content-Type": "multipart/form-data" },
  });
  return data;
}

export async function listAnalyses() {
  const { data } = await client.get("/analyses");
  return data;
}

export async function getAnalysis(id) {
  const { data } = await client.get(`/analyses/${id}`);
  return data;
}

export async function deleteAnalysis(id) {
  const { data } = await client.delete(`/analyses/${id}`);
  return data;
}

export async function getHealth() {
  const { data } = await client.get("/health");
  return data;
}
