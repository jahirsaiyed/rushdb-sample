import { useState } from "react";
import { Button, Card } from "../ui";

interface FeedbackCardProps {
  onSubmit: (score: number, comment: string) => void;
}

export function FeedbackCard({ onSubmit }: FeedbackCardProps) {
  const [score, setScore] = useState(0);
  const [comment, setComment] = useState("");
  const [submitted, setSubmitted] = useState(false);

  function handleSubmit() {
    if (score === 0) return;
    onSubmit(score, comment);
    setSubmitted(true);
  }

  if (submitted) {
    return (
      <Card className="text-center">
        <p className="text-sm text-navy font-medium">Thanks for your feedback!</p>
      </Card>
    );
  }

  return (
    <Card className="animate-[slideUp_200ms_ease-out]">
      <p className="text-sm font-medium text-navy mb-sm">How was your experience?</p>
      <div className="flex gap-xs mb-md">
        {[1, 2, 3, 4, 5].map((n) => (
          <button
            key={n}
            onClick={() => setScore(n)}
            className={`text-2xl cursor-pointer transition-transform hover:scale-110
              ${n <= score ? "grayscale-0" : "grayscale opacity-40"}`}
          >
            ⭐
          </button>
        ))}
      </div>
      <textarea
        value={comment}
        onChange={(e) => setComment(e.target.value)}
        placeholder="Any additional comments? (optional)"
        rows={2}
        className="w-full resize-none rounded-DEFAULT border border-border px-md py-sm text-sm mb-md
          focus:outline-none focus:border-navy"
      />
      <Button onClick={handleSubmit} disabled={score === 0} size="sm">
        Submit Feedback
      </Button>
    </Card>
  );
}
