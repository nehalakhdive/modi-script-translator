import React, { useState, useRef } from 'react';
import axios from 'axios';
import { 
  Upload, 
  Languages, 
  Copy, 
  Download, 
  Image as ImageIcon, 
  Type,
  X, 
  AlertCircle,
  Sparkles
} from 'lucide-react';
import './App.css';

const API_URL = 'http://localhost:8000';

function App() {
  const [image, setImage] = useState(null);
  const [preview, setPreview] = useState(null);
  const [inputText, setInputText] = useState('');
  const [mode, setMode] = useState('image'); // 'image' or 'text'
  const [result, setResult] = useState('');
  const [rawResult, setRawResult] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const fileInputRef = useRef(null);

  const handleImageChange = (e) => {
    const file = e.target.files[0];
    if (file) {
      if (!file.type.startsWith('image/')) {
        setError('Please select a valid image file.');
        return;
      }
      setImage(file);
      const reader = new FileReader();
      reader.onloadend = () => {
        setPreview(reader.result);
      };
      reader.readAsDataURL(file);
      setError(null);
      setResult('');
      setRawResult('');
    }
  };

  const removeImage = () => {
    setImage(null);
    setPreview(null);
    setResult('');
    setRawResult('');
    setError(null);
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  const handleTranslate = async () => {
    if (mode === 'image') {
      if (!image) {
        setError('Please upload an image first.');
        return;
      }
      setLoading(true);
      setError(null);
      setResult('');
      setRawResult('');

      const formData = new FormData();
      formData.append('file', image);

      try {
        const response = await axios.post(`${API_URL}/translate`, formData, {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        });
        setResult(response.data.marathi_text);
        setRawResult(response.data.raw_text);
      } catch (err) {
        console.error(err);
        setError(err.response?.data?.detail || 'Failed to translate image.');
      } finally {
        setLoading(false);
      }
    } else {
      if (!inputText.trim()) {
        setError('Please enter some text to translate.');
        return;
      }
      setLoading(true);
      setError(null);
      setResult('');
      setRawResult('');

      try {
        const response = await axios.post(`${API_URL}/translate-text`, {
          text: inputText
        });
        setResult(response.data.corrected_text);
        setRawResult(response.data.raw_text);
      } catch (err) {
        console.error(err);
        setError(err.response?.data?.detail || 'Failed to translate text.');
      } finally {
        setLoading(false);
      }
    }
  };

  const copyToClipboard = () => {
    navigator.clipboard.writeText(result);
    alert('Copied to clipboard!');
  };

  const downloadTxt = () => {
    const element = document.createElement("a");
    const file = new Blob([result], {type: 'text/plain'});
    element.href = URL.createObjectURL(file);
    element.download = "marathi_translation.txt";
    document.body.appendChild(element);
    element.click();
    document.body.removeChild(element);
  };

  return (
    <div className="container">
      <header>
        <div className="title-section">
          <h1>Marathi Translator <Sparkles size={32} style={{verticalAlign: 'middle', marginLeft: '8px', color: '#fbbf24'}} /></h1>
          <p>Multi-mode Marathi translation powered by GPT-4o Vision</p>
        </div>
        
        <div className="mode-selector">
          <button 
            className={`mode-btn ${mode === 'image' ? 'active' : ''}`}
            onClick={() => { setMode('image'); setResult(''); setError(null); }}
          >
            <ImageIcon size={18} />
            <span>Modi Lipi Image</span>
          </button>
          <button 
            className={`mode-btn ${mode === 'text' ? 'active' : ''}`}
            onClick={() => { setMode('text'); setResult(''); setError(null); }}
          >
            <Type size={18} />
            <span>Modi Script Text</span>
          </button>
        </div>
      </header>

      <div className="translator-grid">
        {/* Input Card */}
        <div className="card">
          <div className="card-title">
            {mode === 'image' ? <ImageIcon size={20} /> : <Type size={20} />}
            <span>{mode === 'image' ? 'Upload Modi Document' : 'Enter Modi Lipi Text'}</span>
          </div>

          <div className="input-content">
            {mode === 'image' ? (
              !preview ? (
                <div 
                  className="upload-zone" 
                  onClick={() => fileInputRef.current.click()}
                >
                  <Upload className="upload-icon" size={48} />
                  <p style={{ fontWeight: 600, marginBottom: '0.5rem' }}>Click to upload or drag and drop</p>
                  <p style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>PNG, JPG or JPEG</p>
                </div>
              ) : (
                <div className="preview-container">
                  <img src={preview} alt="Preview" className="preview-image" />
                  <button className="remove-img" onClick={removeImage} title="Remove image">
                    <X size={20} />
                  </button>
                </div>
              )
            ) : (
              <div className="text-input-container">
                <textarea 
                  className="input-textarea"
                  value={inputText}
                  onChange={(e) => setInputText(e.target.value)}
                  placeholder="Type or paste Modi Lipi text (characters or strings) here..."
                  rows={8}
                />
              </div>
            )}
          </div>

          <input 
            type="file" 
            hidden 
            ref={fileInputRef} 
            onChange={handleImageChange} 
            accept="image/*"
          />

          <button 
            className="btn btn-primary" 
            onClick={handleTranslate}
            disabled={loading || (mode === 'image' ? !image : !inputText.trim())}
          >
            {loading ? (
              <>
                <div className="spinner"></div>
                <span>Processing...</span>
              </>
            ) : (
              <>
                <Languages size={20} />
                <span>{mode === 'image' ? 'Translate Modi to Marathi' : 'Convert Modi to Marathi'}</span>
              </>
            )}
          </button>

          {error && (
            <div className="error-message">
              <AlertCircle size={18} />
              <span>{error}</span>
            </div>
          )}
        </div>

        {/* Output Card */}
        <div className="card">
          <div className="card-title">
            <Languages size={20} />
            <span>Marathi Translation</span>
          </div>

          <div className="output-container">
            {rawResult && (
              <div className="raw-output">
                <label>{mode === 'image' ? 'Extracted Modi Text' : 'Raw Conversion (Dictionary)'}</label>
                <div className="raw-text">{rawResult}</div>
              </div>
            )}
            
            <div className="main-output">
              {mode === 'text' && result && <label>AI Corrected Output <Sparkles size={14} style={{color: '#fbbf24'}} /></label>}
              <textarea 
                value={result} 
                readOnly 
                placeholder={loading ? "Processing..." : "Translation will appear here..."}
                style={{ minHeight: mode === 'text' && rawResult ? '200px' : '350px' }}
              />
            </div>

            {!result && !loading && (
              <div className="placeholder-hint">
                <Languages size={32} style={{opacity: 0.2, marginBottom: '0.5rem'}} />
                <span>Result will appear here</span>
              </div>
            )}
          </div>

          <div className="actions">
            <button 
              className="btn btn-secondary" 
              onClick={copyToClipboard}
              disabled={!result || loading}
            >
              <Copy size={18} />
              <span>Copy</span>
            </button>
            <button 
              className="btn btn-secondary" 
              onClick={downloadTxt}
              disabled={!result || loading}
            >
              <Download size={18} />
              <span>Download</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
