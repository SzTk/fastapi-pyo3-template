//! Pure-Rust logic. No PyO3 types here, so it can be unit-tested with `cargo test`
//! and reused outside Python.
//!
//! (Not named `core`: that would shadow Rust's built-in `core` crate.)

#[derive(Debug, PartialEq, Eq)]
pub struct Stats {
    pub lines: usize,
    pub words: usize,
    pub chars: usize,
    pub bytes: usize,
}

/// Count lines, whitespace-separated words, Unicode scalar values and bytes.
pub fn analyze(text: &str) -> Stats {
    Stats {
        lines: text.lines().count(),
        words: text.split_whitespace().count(),
        chars: text.chars().count(),
        bytes: text.len(),
    }
}

/// ROT13 over ASCII letters; every other byte is passed through unchanged.
pub fn rot13(input: &[u8]) -> Vec<u8> {
    input
        .iter()
        .map(|&b| match b {
            b'a'..=b'z' => (b - b'a' + 13) % 26 + b'a',
            b'A'..=b'Z' => (b - b'A' + 13) % 26 + b'A',
            _ => b,
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn analyze_counts_multibyte_chars() {
        let s = analyze("hello world\nこんにちは");
        assert_eq!(
            s,
            Stats {
                lines: 2,
                words: 3,
                chars: 17,
                bytes: 27
            }
        );
    }

    #[test]
    fn analyze_empty() {
        assert_eq!(
            analyze(""),
            Stats {
                lines: 0,
                words: 0,
                chars: 0,
                bytes: 0
            }
        );
    }

    #[test]
    fn rot13_is_its_own_inverse() {
        let input = b"Hello, World! \xff\x00";
        assert_eq!(rot13(&rot13(input)), input.to_vec());
        assert_eq!(rot13(b"abcXYZ"), b"nopKLM".to_vec());
    }
}
