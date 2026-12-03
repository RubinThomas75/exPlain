# Coding

Trace a normal entry point and its callers before changing behavior. Use the smallest interface that lets a consumer express what it needs. Put shared planning and validation with the code that owns the output shape. Let host applications supply their conversation state, account credentials, and delivery behavior.

For a code explanation, walk through a concrete request from input to result. Show where the state changes, where failures surface, and how a caller can tell that work succeeded. Quote the smallest code fragment that establishes the claim and link to its source.

For changes that cross a repository boundary, identify the pinned dependency and verify the caller with the actual shared code. Test a normal flow and a representative failure at the boundary.
