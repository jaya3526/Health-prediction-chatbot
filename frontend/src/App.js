import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import './App.css';

function App() {
  const [input, setInput] = useState('');
  const [location, setLocation] = useState('');
  const [messages, setMessages] = useState([]);
  const chatEndRef = useRef(null);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim() || !location.trim()) return;

    const newMessages = [...messages, { sender: 'user', content: input }];
    setMessages(newMessages);

    try {
      const response = await axios.post('http://127.0.0.1:5000/analyze_symptoms', {
        symptoms: input,
        location: location
      });

      const data = response.data;

      if (data.error) {
        setMessages([...newMessages, { sender: 'bot', content: data.error }]);
        return;
      }

      const botContent = (
        <div className="bot-card">
          {data.doctor_to_consult && <p><strong>Doctor to Consult:</strong> {data.doctor_to_consult}</p>}
          {data.otc_remedies && <p><strong>OTC Remedies:</strong> {data.otc_remedies.join(', ')}</p>}
          {data.lifestyle_advice && <p><strong>Lifestyle Advice:</strong> {data.lifestyle_advice.join(', ')}</p>}
          {data.risk_level && <p><strong>Risk Level:</strong> {data.risk_level}</p>}
          {data.emergency_alerts && <p><strong>Emergency Alerts:</strong> {data.emergency_alerts}</p>}
          {data.clarifying_questions && <p><strong>Clarifying Questions:</strong> {data.clarifying_questions.join(' | ')}</p>}
          {data.nearby_clinics && (
            <p>
              <strong>Nearby Clinics:</strong>
              {data.nearby_clinics.map((c, idx) => (
                <div key={idx}>{c.name} — {c.address}</div>
              ))}
            </p>
          )}
        </div>
      );

      setMessages([...newMessages, { sender: 'bot', content: botContent }]);
      setInput('');
    } catch (err) {
      setMessages([...newMessages, { sender: 'bot', content: 'Error connecting to AI service.' }]);
    }
  };

  return (
    <div className="chat-container">
      <h1>🩺 AI Health Chatbot</h1>
      <div className="location-input">
        <input
          type="text"
          placeholder="Enter your city or location"
          value={location}
          onChange={(e) => setLocation(e.target.value)}
        />
      </div>

      <div className="chat-box">
        {messages.map((msg, idx) => (
          <div key={idx} className={`chat-message ${msg.sender === 'user' ? 'user' : 'bot'}`}>
            {msg.sender === 'user' ? <p>{msg.content}</p> : msg.content}
          </div>
        ))}
        <div ref={chatEndRef}></div>
      </div>

      <div className="input-area">
        <input
          type="text"
          placeholder="Describe your symptoms..."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
        />
        <button onClick={sendMessage}>Send</button>
      </div>
    </div>
  );
}

export default App;
