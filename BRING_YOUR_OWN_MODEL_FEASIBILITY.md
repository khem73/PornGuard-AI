# Bring-Your-Own-Model Feasibility

## Concept

The public extension ships no model weights. The user supplies a compatible ONNX model. The extension validates identity, checksum, and compatibility, then runs inference locally.

## Feasibility

- Browser extensions can accept file uploads via a file input.
- Large models can be stored in IndexedDB or extension storage, but size limits apply.
- Model validation must check input/output shapes, opset, and class mapping.
- The UI must clearly report whether AI is operational.
- No model may be silently downloaded.

## Licensing questions

- The user, not the project, supplies the weights.
- The project must not redistribute or endorse unclear models.
- Documentation must state that the user is responsible for model rights.

## Limitations

- Higher setup complexity for users.
- No AI capability out of the box.
- Model compatibility risk.

## Conclusion

BYOM is a feasible fallback architecture but reduces the product to a framework unless a cleared model is also provided.
