import { ButtonHTMLAttributes, forwardRef } from "react";
import { cn } from "@/lib/utils";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: "primary" | "secondary" | "ghost";
  size?: "sm" | "md";
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant = "primary", size = "md", disabled, children, ...props }, ref) => {
    const base =
      "inline-flex items-center justify-center gap-2 rounded-full font-medium " +
      "transition-all duration-150 ease-out " +
      "focus:outline-none focus:ring-2 focus:ring-offset-2 " +
      "active:scale-[0.97] " +
      "disabled:cursor-not-allowed disabled:opacity-50 disabled:active:scale-100";

    const variants = {
      primary:
        "bg-neutral-900 text-white shadow-sm hover:bg-neutral-800 hover:shadow-md hover:-translate-y-0.5 focus:ring-neutral-900",
      secondary:
        "bg-white text-neutral-900 border border-neutral-200 hover:border-neutral-300 hover:shadow-sm hover:-translate-y-0.5",
      ghost: "bg-transparent text-neutral-600 hover:bg-neutral-100",
    };

    const sizes = {
      sm: "px-3 py-1.5 text-sm",
      md: "px-5 py-2.5 text-sm",
    };

    return (
      <button
        ref={ref}
        disabled={disabled}
        className={cn(base, variants[variant], sizes[size], className)}
        {...props}
      >
        {children}
      </button>
    );
  }
);

Button.displayName = "Button";