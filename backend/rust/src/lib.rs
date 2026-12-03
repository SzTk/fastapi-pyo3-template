//! PyO3 boundary. Keep this file thin: convert types and errors, release the GIL,
//! and delegate to `logic`.

use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use pyo3::types::PyBytes;

pub mod logic;

/// Result of `analyze_text`. Immutable on the Python side.
#[pyclass(frozen, get_all)]
pub struct TextStats {
    lines: usize,
    words: usize,
    chars: usize,
    bytes: usize,
}

#[pymethods]
impl TextStats {
    fn __repr__(&self) -> String {
        format!(
            "TextStats(lines={}, words={}, chars={}, bytes={})",
            self.lines, self.words, self.chars, self.bytes
        )
    }
}

/// Analyze UTF-8 text. Raises ValueError if `data` is not valid UTF-8.
#[pyfunction]
fn analyze_text(py: Python<'_>, data: &[u8]) -> PyResult<TextStats> {
    let text = std::str::from_utf8(data)
        .map_err(|e| PyValueError::new_err(format!("input is not valid UTF-8: {e}")))?;
    // Release the GIL for CPU-bound work so other Python threads keep running.
    let s = py.detach(|| logic::analyze(text));
    Ok(TextStats {
        lines: s.lines,
        words: s.words,
        chars: s.chars,
        bytes: s.bytes,
    })
}

/// Apply ROT13 to ASCII letters and return `bytes`.
#[pyfunction]
fn rot13(py: Python<'_>, data: &[u8]) -> Py<PyBytes> {
    let out = py.detach(|| logic::rot13(data));
    // Returning Vec<u8> would give Python a list[int]. Wrap it in PyBytes.
    PyBytes::new(py, &out).unbind()
}

#[pymodule]
fn rust_core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<TextStats>()?;
    m.add_function(wrap_pyfunction!(analyze_text, m)?)?;
    m.add_function(wrap_pyfunction!(rot13, m)?)?;
    Ok(())
}
