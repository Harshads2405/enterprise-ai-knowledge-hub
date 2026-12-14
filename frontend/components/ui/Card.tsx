import type { ReactNode } from "react";

type CardProps = {
  children: ReactNode;
  className?: string;
};

export function Card({ children, className = "" }: CardProps) {
  return <section className={`ui-card ${className}`.trim()}>{children}</section>;
}

export function CardHeader({ children, className = "" }: CardProps) {
  return <div className={`ui-card-header ${className}`.trim()}>{children}</div>;
}

export function CardBody({ children, className = "" }: CardProps) {
  return <div className={`ui-card-body ${className}`.trim()}>{children}</div>;
}

export function CardFooter({ children, className = "" }: CardProps) {
  return <div className={`ui-card-footer ${className}`.trim()}>{children}</div>;
}
