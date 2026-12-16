import React from 'react';
import { AlertTriangle, RotateCcw, ShieldAlert } from 'lucide-react';

/**
 * Robust React Error Boundary for isolated component fault containment.
 * Prevents runtime or rendering crashes in any view from causing a global white-screen.
 */
export default class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = {
      hasError: false,
      error: null,
      errorInfo: null,
    };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    console.error(`[ErrorBoundary - ${this.props.viewName || 'Component'}] Caught runtime error:`, error, errorInfo);
    this.setState({ errorInfo });
  }

  handleReset = () => {
    this.setState({ hasError: false, error: null, errorInfo: null });
    if (this.props.onReset) {
      this.props.onReset();
    }
  };

  render() {
    if (this.state.hasError) {
      const viewTitle = this.props.viewName || 'Isolated Module';
      return (
        <div className="h-full flex items-center justify-center p-6 select-text">
          <div
            className="neo-card p-6 max-w-lg w-full flex flex-col items-center text-center gap-4"
            style={{ borderRadius: '24px', border: '1px solid rgba(220, 38, 38, 0.3)' }}
          >
            <div
              className="neo-card-sm flex items-center justify-center shrink-0"
              style={{
                width: 52,
                height: 52,
                borderRadius: '16px',
                color: '#dc2626',
                background: 'rgba(220, 38, 38, 0.1)',
              }}
            >
              <ShieldAlert size={28} />
            </div>

            <div>
              <div className="flex items-center justify-center gap-2 mb-1">
                <span
                  className="neo-badge px-2.5 py-0.5 text-red-600 bg-red-100/80"
                  style={{ fontSize: '10px', fontWeight: 800 }}
                >
                  FAULT CONTAINMENT
                </span>
              </div>
              <h3 style={{ fontFamily: "'Nunito', sans-serif", fontWeight: 800, fontSize: '16px', color: '#181c2e' }}>
                {viewTitle} Encountered an Error
              </h3>
              <p style={{ fontSize: '11.5px', color: '#626983', marginTop: 4, lineHeight: 1.5 }}>
                A runtime exception occurred inside this isolated view. Other navigation tabs and background services remain active and operational.
              </p>
            </div>

            {this.state.error && (
              <div
                className="neo-inset p-3 w-full text-left overflow-x-auto thin-scrollbar"
                style={{
                  borderRadius: '12px',
                  background: 'rgba(220, 38, 38, 0.05)',
                  borderColor: 'rgba(220, 38, 38, 0.2)',
                }}
              >
                <div className="flex items-center gap-1.5 mb-1 text-red-700 font-bold" style={{ fontSize: '11px' }}>
                  <AlertTriangle size={13} />
                  <span>{this.state.error.name || 'Error'}:</span>
                </div>
                <p style={{ fontSize: '11px', color: '#b91c1c', fontFamily: "'JetBrains Mono', monospace" }}>
                  {this.state.error.message || 'An unknown error occurred.'}
                </p>
              </div>
            )}

            <button
              onClick={this.handleReset}
              className="neo-btn-primary flex items-center justify-center gap-2 px-5 py-2.5 w-full"
              style={{ fontSize: '12.5px', borderRadius: '14px', fontWeight: 800 }}
            >
              <RotateCcw size={15} />
              <span>Reset &amp; Reload View</span>
            </button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

