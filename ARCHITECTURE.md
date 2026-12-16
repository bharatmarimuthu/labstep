# How LabStep works

[Back to the demo](README.md)

The simulator knows which step it scheduled. The model sees only the video. Keeping those two paths separate lets me check a prediction against the event log without sending the answer to the classifier.

```mermaid
flowchart TD
    Run["Synthetic run"] --> Video["Video"]
    Run --> Log["Timestamped events"]
    Video --> Clips["Aligned clips"]
    Log -->|Timing| Clips
    Log --> Labels["Reference labels"]
    Clips -->|Three ordered frames| Model["Video classifier"]
    Model --> Result["Structured prediction"]
    Result --> Review["FastAPI response or Gradio timeline"]
    Result --> Score["Offline evaluation"]
    Labels --> Score
```

## Building the benchmark

I generated 288 clips from 48 runs with OpenCV. I used event timestamps to cut the clips, accounting for the delay between logging a step and seeing it on screen. The target is the scheduled step. If the simulation skips an action, the target can be hard to infer from the clip alone.

Each complete run belongs to one split. Adjacent clips share backgrounds and objects, so a random clip split could put nearly identical scenes on both sides of the evaluation. I used 144 training clips, 36 validation clips and three held-out groups of 36. The groups test familiar overhead views, an unseen sequence and Hard-Sim.

## Choosing the model

I compared four approaches on the same 36 validation clips.

| Model | Correct steps | Step accuracy |
| --- | ---: | ---: |
| Majority class | 12 | 33.3% |
| Frozen ResNet-18 + logistic regression | 35 | 97.2% |
| Zero-shot SmolVLM2 | 6 | 16.7% |
| SmolVLM2 with LoRA | 8 | 22.2% |

I used the frozen encoder for the demo. It led on step accuracy and fault F1 in validation. Each clip contributes three frame embeddings in time order. Separate classifiers predict the step, the set of visible objects and the fault state.

The LoRA run used 32 updates on CPU. That short run tells me which model worked best for this demo. A larger training budget could change the comparison.

## Reading a prediction

FastAPI scores one uploaded clip. Gradio splits longer videos into one-second windows, so an action can cross a window boundary. The video in this repository uses aligned test clips and adds captions after inference.

The review flag and the fault flag answer different questions.

- **Review** asks whether the step confidence is below 70%. A confident mistake can pass this check.
- **Fault** asks whether the fault score exceeds a cutoff selected on normal validation clips. The cutoff allows at most one false alarm on those 30 clips. The rate can change on new views.

The demonstration measures step recognition on synthetic video. It provides no evidence of safety or reliability on physical equipment.
