import { useState, useEffect } from "react";
import { Mic, Play, Plus, Trash2, Loader2, Save } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Slider } from "@/components/ui/slider";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { toast } from "sonner";

import { apiClient } from "@/lib/api";

// --- FAANG-Level API Integration ---
// In a real app, this base URL would come from env variables
const API_BASE_URL = "/companies/me";

const fetchVoiceSettings = async () => {
  const res = await apiClient(`${API_BASE_URL}/voice-settings`);
  // If no endpoint yet, return mock data wrapped in a promise to prevent crash
  if (!res.ok && res.status !== 404) throw new Error("Failed to fetch voice settings");
  if (res.status === 404) {
    return {
      voice_provider: "elevenlabs",
      stability: 60,
      speaking_speed: 100,
      pitch_level: 50,
      objection_playbook: [
        { o: "It's too expensive", r: "I understand. Our EMI plans start at just ₹999/month with zero down payment." },
        { o: "Not interested", r: "No problem. Can I share a 30-second summary so you can decide later?" },
      ]
    };
  }
  return res.json();
};

const updateVoiceSettings = async (data: any) => {
  const res = await apiClient(`${API_BASE_URL}/voice-settings`, {
    method: "PATCH",
    body: JSON.stringify(data),
  });
  if (!res.ok) throw new Error("Failed to update voice settings");
  return res.json();
};

export default function Voice() {
  const queryClient = useQueryClient();
  const [playing, setPlaying] = useState(false);

  // 1. High-Performance Data Fetching with Caching & SWR strategy
  const { data: voiceData, isLoading } = useQuery({
    queryKey: ["voiceSettings"],
    queryFn: fetchVoiceSettings,
  });

  // 2. Optimistic UI Updates via Mutations
  const mutation = useMutation({
    mutationFn: updateVoiceSettings,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["voiceSettings"] });
      toast.success("Voice configuration saved successfully!", {
        description: "AI agent will use these settings for the next call.",
      });
    },
    onError: () => {
      toast.error("Failed to save changes.", {
        description: "Please check your network and try again.",
      });
    },
  });

  // 3. Local State mapped to Server Data
  const [stability, setStability] = useState([60]);
  const [speed, setSpeed] = useState([100]);
  const [pitch, setPitch] = useState([50]);
  const [provider, setProvider] = useState("elevenlabs");
  const [playbook, setPlaybook] = useState<{ o: string; r: string }[]>([]);

  useEffect(() => {
    if (voiceData) {
      setStability([voiceData.stability ?? 60]);
      setSpeed([voiceData.speaking_speed ?? 100]);
      setPitch([voiceData.pitch_level ?? 50]);
      setProvider(voiceData.voice_provider ?? "elevenlabs");
      setPlaybook(voiceData.objection_playbook ?? []);
    }
  }, [voiceData]);

  const handleSave = () => {
    mutation.mutate({
      voice_provider: provider,
      stability: stability[0],
      speaking_speed: speed[0],
      pitch_level: pitch[0],
      objection_playbook: playbook,
    });
  };

  if (isLoading) {
    return (
      <div className="flex h-[50vh] w-full items-center justify-center">
        <Loader2 className="h-8 w-8 animate-spin text-primary" />
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">AI Voice Agent</h1>
          <p className="text-sm text-muted-foreground">Tune the voice and conversation playbook.</p>
        </div>
        <Button onClick={handleSave} disabled={mutation.isPending} className="bg-primary text-primary-foreground shadow-lg hover:shadow-primary/25 transition-all">
          {mutation.isPending ? <Loader2 className="mr-2 h-4 w-4 animate-spin" /> : <Save className="mr-2 h-4 w-4" />}
          {mutation.isPending ? "Saving..." : "Save Configuration"}
        </Button>
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        {/* Voice Configuration */}
        <div className="rounded-xl border border-border bg-card p-6 space-y-6 shadow-sm">
          <h3 className="font-semibold text-lg">Acoustic Tuning</h3>
          <div>
            <Label className="mb-2 block text-muted-foreground">Voice Engine Provider</Label>
            <Select value={provider} onValueChange={setProvider}>
              <SelectTrigger className="w-full bg-background"><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="elevenlabs">ElevenLabs · Ultra-Realistic (Low Latency)</SelectItem>
                <SelectItem value="azure">Azure · Neural (Cost Optimized)</SelectItem>
                <SelectItem value="google">Google · WaveNet</SelectItem>
              </SelectContent>
            </Select>
          </div>

          <div className="space-y-5">
            {[
              { label: "Stability (Emotion Level)", val: stability, set: setStability, suffix: "%", max: 100 },
              { label: "Speaking Speed", val: speed, set: setSpeed, suffix: "%", max: 200 },
              { label: "Voice Pitch", val: pitch, set: setPitch, suffix: "", max: 100 },
            ].map((s) => (
              <div key={s.label}>
                <div className="flex justify-between mb-2">
                  <Label className="text-muted-foreground">{s.label}</Label>
                  <span className="text-sm font-medium tabular-nums text-foreground">{s.val[0]}{s.suffix}</span>
                </div>
                <Slider value={s.val} onValueChange={s.set} max={s.max} step={1} className="py-2" />
              </div>
            ))}
          </div>

          <div className="rounded-lg border border-border bg-background p-4 mt-6">
            <div className="flex items-center justify-between mb-3">
              <span className="text-sm font-medium">Voice Preview Engine</span>
              <Button size="sm" onClick={() => setPlaying((p) => !p)} variant={playing ? "destructive" : "secondary"}>
                {playing ? <Mic className="mr-2 h-3.5 w-3.5" /> : <Play className="mr-2 h-3.5 w-3.5" />}
                {playing ? "Stop Test" : "Synthesize Sample"}
              </Button>
            </div>
            {/* Real-time wave animation simulation */}
            <div className="flex items-end justify-center h-16 gap-[3px] overflow-hidden rounded bg-muted/30 p-2">
              {Array.from({ length: 40 }).map((_, i) => (
                <div
                  key={i}
                  className="w-1.5 rounded-full bg-primary/80 transition-all"
                  style={{
                    height: playing ? `${10 + Math.abs(Math.sin((i + Date.now() / 150) / 2)) * 90}%` : "15%",
                    animation: playing ? `pulse ${0.4 + (i % 4) * 0.1}s ease-in-out infinite alternate` : undefined,
                  }}
                />
              ))}
            </div>
          </div>
        </div>

        {/* Playbook */}
        <div className="rounded-xl border border-border bg-card p-6 shadow-sm flex flex-col max-h-[800px]">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="font-semibold text-lg">Dynamic Playbook</h3>
              <p className="text-xs text-muted-foreground">Train the AI on real-time objection handling.</p>
            </div>
            <Button size="sm" variant="outline" onClick={() => setPlaybook([{ o: "", r: "" }, ...playbook])}>
              <Plus className="mr-2 h-3.5 w-3.5" /> Add Rule
            </Button>
          </div>
          
          <div className="space-y-4 flex-1 overflow-y-auto pr-2 custom-scrollbar">
            {playbook.length === 0 && (
              <div className="text-center py-10 text-sm text-muted-foreground border border-dashed rounded-lg bg-muted/10">
                No active rules. Add an objection trigger to train your agent.
              </div>
            )}
            
            {playbook.map((p, i) => (
              <div key={i} className="rounded-lg border border-border bg-background p-4 space-y-3 relative group transition-all hover:border-primary/50">
                <Button 
                  variant="ghost" 
                  size="icon" 
                  className="absolute right-2 top-2 h-7 w-7 text-destructive opacity-0 group-hover:opacity-100 transition-opacity hover:bg-destructive/10"
                  onClick={() => setPlaybook(playbook.filter((_, x) => x !== i))}
                >
                  <Trash2 className="h-4 w-4" />
                </Button>
                <div>
                  <Label className="text-xs font-semibold text-muted-foreground mb-1.5 block uppercase tracking-wider">Trigger (Customer Says)</Label>
                  <Input
                    placeholder="e.g., I'm not interested right now"
                    value={p.o}
                    onChange={(e) => {
                      const next = [...playbook]; next[i].o = e.target.value; setPlaybook(next);
                    }}
                    className="bg-muted/50 border-none focus-visible:ring-1"
                  />
                </div>
                <div>
                  <Label className="text-xs font-semibold text-muted-foreground mb-1.5 block uppercase tracking-wider">Action (AI Responds)</Label>
                  <Textarea
                    placeholder="e.g., I completely understand. Can I just leave you with..."
                    value={p.r}
                    onChange={(e) => {
                      const next = [...playbook]; next[i].r = e.target.value; setPlaybook(next);
                    }}
                    rows={2}
                    className="resize-none bg-muted/50 border-none focus-visible:ring-1"
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}