interface ChatMessageProps {
  sender: "anjali" | "customer";
  text: string;
  index: number;
}

const ChatMessage = ({ sender, text, index }: ChatMessageProps) => {
  return (
    <div
      className={`flex w-full ${sender === "customer" ? "justify-end" : "justify-start"}`}
      style={{
        animation: "fade-up-in 0.4s ease-out forwards",
        animationDelay: `${index * 0.08}s`,
        opacity: 0,
      }}
    >
      <div
        className={`max-w-[75%] rounded-2xl px-4 py-3 font-body text-sm leading-relaxed ${
          sender === "customer"
            ? "bg-primary/20 text-foreground"
            : "glass-panel text-foreground"
        }`}
      >
        {sender === "anjali" && (
          <span className="mb-1 block text-xs font-semibold text-primary">Anjali</span>
        )}
        {text}
      </div>
    </div>
  );
};

export default ChatMessage;
