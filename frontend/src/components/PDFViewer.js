import React, { useState, useEffect } from 'react';
import { eldLogsAPI } from '../services/api';

const PDFViewer = () => {
  const [pdfs, setPdfs] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selectedPdf, setSelectedPdf] = useState(null);
  const [pdfUrl, setPdfUrl] = useState('');

  useEffect(() => {
    loadPDFs();
  }, []);

  const loadPDFs = async () => {
    try {
      setLoading(true);
      const response = await eldLogsAPI.listPDFs();
      setPdfs(response.data);
    } catch (err) {
      setError('Failed to load PDF files');
      console.error('Load PDFs error:', err);
    } finally {
      setLoading(false);
    }
  };

  const downloadPDF = async (filename) => {
    try {
      const response = await eldLogsAPI.downloadPDF(filename);
      const blob = new Blob([response.data], { type: 'application/pdf' });
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      setError('Failed to download PDF');
    }
  };

  const viewPDF = async (filename) => {
    try {
      const response = await eldLogsAPI.downloadPDF(filename);
      const blob = new Blob([response.data], { type: 'application/pdf' });
      const url = window.URL.createObjectURL(blob);
      setPdfUrl(url);
      setSelectedPdf(filename);
    } catch (err) {
      setError('Failed to load PDF for viewing');
    }
  };

  const closePDF = () => {
    if (pdfUrl) {
      window.URL.revokeObjectURL(pdfUrl);
    }
    setPdfUrl('');
    setSelectedPdf(null);
  };

  const formatFileSize = (bytes) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  const formatDate = (dateString) => {
    return new Date(dateString).toLocaleString();
  };

  if (loading) {
    return (
      <div className="terminal-output">
        <div className="loading-container">
          <span className="loading"></span>
          <span>Loading PDF files...</span>
        </div>
      </div>
    );
  }

  return (
    <div>
      <div className="card">
        <div className="card-header">
          <div className="card-title">PDF REPORTS MANAGEMENT</div>
        </div>

        <div className="terminal-output">
          <div className="output-line">
            <span className="terminal-prompt">$</span> Available PDF Reports: {pdfs.length}
          </div>
        </div>
      </div>

      {error && (
        <div className="error-message">
          ERROR: {error}
        </div>
      )}

      {/* PDF List */}
      <div className="card">
        <div className="card-header">
          <div className="card-title">GENERATED PDF FILES</div>
        </div>

        {pdfs.length > 0 ? (
          <div className="terminal-output">
            <table className="table">
              <thead>
                <tr>
                  <th>Filename</th>
                  <th>Size</th>
                  <th>Created</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {pdfs.map((pdf, index) => (
                  <tr key={index}>
                    <td>{pdf.filename}</td>
                    <td>{formatFileSize(pdf.size)}</td>
                    <td>{formatDate(pdf.created_at)}</td>
                    <td>
                      <div style={{ display: 'flex', gap: '5px', flexWrap: 'wrap' }}>
                        <button
                          onClick={() => viewPDF(pdf.filename)}
                          className="btn"
                          style={{ padding: '2px 8px', fontSize: '12px' }}
                        >
                          VIEW
                        </button>
                        <button
                          onClick={() => downloadPDF(pdf.filename)}
                          className="btn btn-success"
                          style={{ padding: '2px 8px', fontSize: '12px' }}
                        >
                          DOWNLOAD
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="terminal-output">
            <div className="output-line terminal-warning">
              <span className="terminal-prompt">$</span> No PDF files found
            </div>
            <div className="output-line terminal-info">
              <span className="terminal-prompt">$</span> Generate PDFs from ELD logs to see them here
            </div>
          </div>
        )}
      </div>

      {/* PDF Viewer Modal */}
      {selectedPdf && pdfUrl && (
        <div className="card" style={{ position: 'fixed', top: '50px', left: '50px', right: '50px', bottom: '50px', zIndex: 1000, background: '#000' }}>
          <div className="card-header">
            <div className="card-title">
              PDF VIEWER: {selectedPdf}
              <button
                onClick={closePDF}
                className="btn btn-danger"
                style={{ float: 'right', padding: '5px 10px' }}
              >
                CLOSE
              </button>
            </div>
          </div>
          
          <div style={{ height: 'calc(100% - 60px)', overflow: 'hidden' }}>
            <iframe
              src={pdfUrl}
              style={{ width: '100%', height: '100%', border: 'none' }}
              title={selectedPdf}
            />
          </div>
        </div>
      )}

      {/* Quick Actions */}
      <div className="card">
        <div className="card-header">
          <div className="card-title">QUICK ACTIONS</div>
        </div>
        
        <div className="terminal-output">
          <div className="output-line">
            <span className="terminal-prompt">$</span> 
            <button onClick={loadPDFs} className="btn" style={{ marginLeft: '10px' }}>
              REFRESH LIST
            </button>
          </div>
          <div className="output-line">
            <span className="terminal-prompt">$</span> 
            <a href="/eld-logs" className="btn" style={{ marginLeft: '10px', textDecoration: 'none' }}>
              GENERATE NEW PDFS
            </a>
          </div>
        </div>
      </div>

      {/* Instructions */}
      <div className="card">
        <div className="card-header">
          <div className="card-title">INSTRUCTIONS</div>
        </div>
        
        <div className="terminal-output">
          <div className="output-line terminal-info">
            <span className="terminal-prompt">$</span> To generate PDFs:
          </div>
          <div className="output-line output-indent">
            1. Go to ELD Logs section
          </div>
          <div className="output-line output-indent">
            2. Create or edit an ELD log
          </div>
          <div className="output-line output-indent">
            3. Click "PDF" button to generate PDF
          </div>
          <div className="output-line terminal-info">
            <span className="terminal-prompt">$</span> PDF Features:
          </div>
          <div className="output-line output-indent">
            • VIEW: Open PDF in browser viewer
          </div>
          <div className="output-line output-indent">
            • DOWNLOAD: Save PDF to your computer
          </div>
          <div className="output-line output-indent">
            • All PDFs include digital signatures
          </div>
        </div>
      </div>
    </div>
  );
};

export default PDFViewer;
