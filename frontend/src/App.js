import React, { useState } from "react";
import { ThemeProvider, createTheme, CssBaseline, Container, Box } from "@mui/material";
import Navbar from "./components/Navbar";
import PDFUploader from "./components/PDFUploader";
import QAChat from "./components/QAChat";
import { uploadPDF, askQuestion } from "./api"; // ✅ backend API

export default function App() {
  const [darkMode, setDarkMode] = useState(false);
  const [pdfFile, setPdfFile] = useState(null);
  const [uploadMessage, setUploadMessage] = useState("");
  const [chatHistory, setChatHistory] = useState([]);

  const theme = createTheme({
    palette: { mode: darkMode ? "dark" : "light" },
    shape: { borderRadius: 16 },
  });

  // ✅ PDF upload
  const handleUpload = async (file) => {
    setUploadMessage("Uploading...");
    try {
      const res = await uploadPDF(file);
      setUploadMessage(res.data.message);
      setPdfFile(file);
    } catch (err) {
      console.error(err);
      setUploadMessage("Upload failed!");
    }
  };

  // ✅ Ask Question
  const handleAskQuestion = async (question) => {
    if (!pdfFile) {
      alert("Please upload a PDF first!");
      return;
    }
    try {
      const res = await askQuestion(question);
      const answers = Array.isArray(res.data.answers) ? res.data.answers : [];
      setChatHistory((prev) => [...prev, { question, answers }]);
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Navbar darkMode={darkMode} setDarkMode={setDarkMode} />
      <Container maxWidth="md">
        <Box mt={4}>
          <PDFUploader
            setPdfFile={setPdfFile}
            handleUpload={handleUpload}
            uploadMessage={uploadMessage}
          />
          {pdfFile && (
            <QAChat chatHistory={chatHistory} handleAskQuestion={handleAskQuestion} />
          )}
        </Box>
      </Container>
    </ThemeProvider>
  );
}
