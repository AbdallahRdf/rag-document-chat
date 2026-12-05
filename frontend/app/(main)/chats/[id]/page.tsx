"use client";

import { Button } from "@/components/ui/button";
import { ArrowUp, Paperclip } from "lucide-react";
import { useState } from "react";
import TextareaAutosize from "react-textarea-autosize";

export default function ChatPage() {
    const [prompt, setPrompt] = useState<string>("");
    return (
        <div className="flex flex-col flex-1 items-center px-16 pb-6 justify-end font-sans">
            <div className="bg-neutral-700/70 text-zinc-50 p-4 flex flex-col gap-2 rounded-3xl w-full max-w-3xl">
                <form onSubmit={() => { }}>
                    <div className="ps-1 pe-4">
                        <TextareaAutosize
                            minRows={1}
                            maxRows={6}
                            value={prompt}
                            onChange={e => setPrompt(e.currentTarget.value)}
                            placeholder="Ask anything privately..."
                            className="w-full selection:bg-sky-700/70 border-none outline-none resize-none bg-transparent text-neutral-100 placeholder:text-neutral-500"
                        />
                    </div>
                    <div className="flex justify-between">
                        <Button className="rounded-full py-0 px-1 bg-transparent hover:bg-neutral-600 text-neutral-300 cursor-pointer">
                            <Paperclip className="size-5 p-0" />
                        </Button>

                        <Button
                            disabled={prompt.length <= 0}
                            className={`${prompt.length > 0 ? "bg-neutral-100 hover:bg-neutral-2  00 text-neutral-800 cursor-pointer" : "bg-transparent hover:bg-transparent text-neutral-500"} rounded-full py-0 px-1`}
                        >
                            <ArrowUp className="size-5 p-0" />
                        </Button>
                    </div>
                </form>
            </div>
        </div>
    );
}
