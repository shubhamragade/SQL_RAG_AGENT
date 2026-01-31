import { cn } from '@/lib/utils';

interface LoadingIndicatorProps {
  className?: string;
}

export function LoadingIndicator({ className }: LoadingIndicatorProps) {
  return (
    <div className={cn("flex items-center gap-3 py-4", className)}>
      <div className="flex gap-1">
        <span className="w-2 h-2 bg-primary rounded-full animate-pulse-glow" style={{ animationDelay: '0ms' }} />
        <span className="w-2 h-2 bg-primary rounded-full animate-pulse-glow" style={{ animationDelay: '150ms' }} />
        <span className="w-2 h-2 bg-primary rounded-full animate-pulse-glow" style={{ animationDelay: '300ms' }} />
      </div>
      <span className="text-sm text-muted-foreground">
        Processing your query...
      </span>
    </div>
  );
}

export function SkeletonResult() {
  return (
    <div className="result-card animate-fade-in">
      <div className="flex items-center gap-2 mb-4">
        <div className="h-6 w-24 bg-muted rounded-full animate-pulse" />
      </div>
      <div className="space-y-3">
        <div className="h-4 bg-muted rounded animate-pulse w-full" />
        <div className="h-4 bg-muted rounded animate-pulse w-3/4" />
        <div className="h-4 bg-muted rounded animate-pulse w-1/2" />
      </div>
    </div>
  );
}
