import axios from "axios";

const API_BASE = "http://127.0.0.1:8000";  // backend URL

export const uploadPDF = (file) => {
  const formData = new FormData();
  formData.append("file", file);
  return axios.post(`${API_BASE}/upload_pdf`, formData, {
    headers: { "Content-Type": "multipart/form-data" },
  });
};

export const askQuestion = (question) => {
  const formData = new FormData();
  formData.append("question", question);
  return axios.post(`${API_BASE}/ask_question`, formData);
};
