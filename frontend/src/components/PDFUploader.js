import React, { useState } from "react";
import { Box, Button, Typography, Paper } from "@mui/material";
import UploadFileIcon from "@mui/icons-material/UploadFile";

export default function PDFUploader({ handleUpload, uploadMessage }) {
  const [selectedFile, setSelectedFile] = useState(null);

  const handleChange = (e) => {
    const file = e.target.files[0];
    if (file && file.type === "application/pdf") {
      setSelectedFile(file);
      handleUpload(file);
    } else {
      alert("Please select a PDF file only!");
    }
  };

  return (
    <Paper sx={{ p: 4, textAlign: "center", boxShadow: 3 }}>
      <UploadFileIcon sx={{ fontSize: 50, color: "primary.main" }} />
      <Typography variant="h6" gutterBottom>
        Upload your PDF
      </Typography>
      <Button variant="contained" component="label">
        Select PDF
        <input type="file" hidden onChange={handleChange} />
      </Button>
      {selectedFile && (
        <Typography variant="body2" sx={{ mt: 2 }}>
          Selected: {selectedFile.name}
        </Typography>
      )}
      {uploadMessage && (
        <Typography sx={{ mt: 1 }} color="secondary">
          {uploadMessage}
        </Typography>
      )}
    </Paper>
  );
}
