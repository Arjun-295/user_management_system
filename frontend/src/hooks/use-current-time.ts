"use client";

import { useEffect, useState } from "react";

export function useCurrentTime(): number {
  const [currentTime, setCurrentTime] = useState(
    () => Math.floor(Date.now() / 1000)
  );

  useEffect(() => {
    const timer = window.setInterval(() => {
      setCurrentTime(Math.floor(Date.now() / 1000));
    }, 1000);

    return () => window.clearInterval(timer);
  }, []);

  return currentTime;
}
