//! Ultra-fast Integer-based Flow Execution Engine

pub struct Flow {
    pub ops: Vec<u8>,
    pub next: Vec<usize>,
    pub text: Vec<&'static str>,
}

impl Flow {
    /// Executes the flow completely in memory. Target time: < 0.1ms
    pub fn run(&self, ctx: &[i32], _query_text: &str) -> String {
        let mut state = 0;

        loop {
            match self.ops[state] {
                0 => {
                    // Op 0: Speak
                    return self.text[state].to_string();
                }
                2 => {
                    // Op 2: Decision mapping (e.g. check intent in ctx[0])
                    // ctx[0] is the intent_id matched by the edge STT/Intent Engine
                    if ctx[0] == 1 { 
                        state = 2; // Jump to state 2
                        continue; 
                    } else {
                        // Fallback state
                        state = 1;
                        continue;
                    }
                }
                99 => {
                    // Op 99: Dead end. Handoff to heavy LLM
                    return format!("Handling complex query via LLM: {}", _query_text);
                }
                _ => break, // End of flow
            }
        }
        "".to_string()
    }
}

// Example usage test
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_fast_flow() {
        let flow = Flow {
            ops: vec![0, 2, 0],
            next: vec![1, 0, 0],
            text: vec!["Hello, how can I help?", "", "Here is your loan information"],
        };

        let ctx = vec![1, 0, 0, 0]; // Intent 1 is matched
        let response = flow.run(&ctx, "");
        assert_eq!(response, "Here is your loan information");
    }
}
