"""Rowen's asassn_v3.py, run as it is but for a generic client name. Fable 5.2."""
import sys
sys.path.insert(0, "sky")
import asassn_v3
asassn_v3.UA = "research-client/1.0"
sys.argv = ["asassn_v3.py", "sky/review-step3-1228/fable/look.ids", "runs/sky/asassn/review-fable-1228"]
asassn_v3.main()
