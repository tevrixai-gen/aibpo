import { Sentiment } from "@/lib/mock";
import { cn } from "@/lib/utils";

const styles: Record<Sentiment, string> = {
  positive: "bg-success/15 text-success border-success/30",
  neutral: "bg-muted text-muted-foreground border-border",
  negative: "bg-destructive/15 text-destructive border-destructive/30",
};

export function SentimentBadge({ value }: { value: Sentiment }) {
  return (
    <span className={cn("inline-flex items-center px-2 py-0.5 rounded-md border text-[11px] font-medium capitalize", styles[value])}>
      {value}
    </span>
  );
}