export const RouteFallback = () => (
  <div className="flex h-screen w-full items-center justify-center bg-background">
    <div className="flex items-center gap-3 text-muted-foreground">
      <span className="h-2 w-2 animate-pulse rounded-full bg-primary" />
      <span className="font-mono text-xs uppercase tracking-widest">Loading workspace</span>
    </div>
  </div>
);