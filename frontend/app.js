import React, { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { setComplaintData } from './store';
import axios from 'axios';

function App() {
  const [inputText, setInputText] = useState('');
  const [loading, setLoading] = useState(false);
  
  // Redux se data nikalna
  const dispatch = useDispatch();
  const extractedData = useSelector((state) => state.complaint.data);

  const handleSubmit = async () => {
    if (!inputText) return;
    setLoading(true);
    try {
      // Backend ko data bhej rahe hain
      const response = await axios.post('http://127.0.0.1:8000/api/submit-complaint', {
        text: inputText
      });
      // Jo JSON wapas aayega usko Redux me save karenge
      dispatch(setComplaintData(response.data.extracted_data));
    } catch (error) {
      console.error("Error connecting to backend", error);
      alert("Backend error! Make sure Python server is running.");
    }
    setLoading(false);
  };

  return (
    <div style={{ padding: '40px', fontFamily: 'Inter, sans-serif' }}>
      <h2>AI Complaint Intake Assistant</h2>
      
      <div style={{ marginBottom: '20px' }}>
        <textarea 
          rows="5" 
          cols="60" 
          placeholder="Paste customer complaint email or text here..."
          value={inputText}
          onChange={(e) => setInputText(e.target.value)}
          style={{ width: '100%', padding: '10px' }}
        />
        <br/>
        <button 
          onClick={handleSubmit} 
          disabled={loading}
          style={{ padding: '10px 20px', marginTop: '10px', backgroundColor: '#007bff', color: 'white', border: 'none', cursor: 'pointer' }}
        >
          {loading ? "Analyzing by AI..." : "Process Complaint"}
        </button>
      </div>

      {extractedData && (
        <div style={{ border: '1px solid #ccc', padding: '20px', borderRadius: '8px', backgroundColor: '#f9f9f9' }}>
          <h3>Extracted Details (Saved to DB):</h3>
          <p><strong>Customer Name:</strong> {extractedData.customer_name}</p>
          <p><strong>Product Name:</strong> {extractedData.product_name}</p>
          <p><strong>Complaint Type:</strong> {extractedData.complaint_type}</p>
        </div>
      )}
    </div>
  );
}

export default App;