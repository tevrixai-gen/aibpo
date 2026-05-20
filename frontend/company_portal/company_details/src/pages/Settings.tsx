import { useState, useEffect } from "react";
import { useAuthStore } from "@/stores/authStore";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Card, CardContent, CardDescription, CardHeader, CardTitle, CardFooter } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { toast } from "sonner";
import { Loader2, Upload, Clock, Globe, Settings as SettingsIcon, Building, Trash2 } from "lucide-react";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Checkbox } from "@/components/ui/checkbox";

import { apiClient } from "@/lib/api";

export default function Settings() {
  const [loading, setLoading] = useState(false);
  const company = useAuthStore((s) => s.company);
  const [profile, setProfile] = useState<any>(null);
  const [settings, setSettings] = useState<any>(null);
  const [workingHours, setWorkingHours] = useState<any[]>([]);
  const [languages, setLanguages] = useState<string[]>([]);
  const [logoPreview, setLogoPreview] = useState<string | null>(null);

  useEffect(() => {
    // In a real app, you'd fetch all these on mount
    // For now, we'll initialize with some defaults or partial data
  }, []);

  const handleProfileUpdate = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setLoading(true);
    const data = Object.fromEntries(new FormData(e.currentTarget));
    try {
      await apiClient("/company/profile", { method: "PATCH", body: JSON.stringify(data) });
      toast.success("Profile updated!");
    } catch (err: any) {
      toast.error(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleLogoUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setLoading(true);
    try {
      // 1. Get upload URL
      const res = await apiClient("/company/logo/upload-url", {
        method: "POST",
        body: JSON.stringify({
          filename: file.name,
          content_type: file.type,
        })
      });
      const { upload_url, file_key } = await res.json();

      // 2. Upload to Minio/S3
      await fetch(upload_url, {
        method: "PUT",
        body: file,
        headers: { "Content-Type": file.type },
      });

      // 3. Confirm to backend - backend expects 'object_key'
      await apiClient("/company/logo", { method: "PATCH", body: JSON.stringify({ object_key: file_key }) });
      
      setLogoPreview(URL.createObjectURL(file));
      toast.success("Logo uploaded successfully!");
    } catch (err: any) {
      toast.error("Logo upload failed: " + err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleSettingsUpdate = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
    setLoading(true);
    const data = Object.fromEntries(new FormData(e.currentTarget));
    try {
      await apiClient("/company/settings", {
        method: "PATCH",
        body: JSON.stringify({
          ...data,
          allowed_concurrent_calls: parseInt(data.allowed_concurrent_calls as string),
        })
      });
      toast.success("Operations settings updated!");
    } catch (err: any) {
      toast.error(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleWorkingHoursUpdate = async () => {
    setLoading(true);
    try {
      await apiClient("/company/working-hours", { method: "PUT", body: JSON.stringify(workingHours) });
      toast.success("Working hours saved!");
    } catch (err: any) {
      toast.error(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleLanguagesUpdate = async () => {
    setLoading(true);
    try {
      await apiClient("/company/languages", { method: "PUT", body: JSON.stringify({ languages }) });
      toast.success("Supported languages updated!");
    } catch (err: any) {
      toast.error(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6 animate-in fade-in slide-in-from-bottom-4 duration-500">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Company Settings</h1>
        <p className="text-muted-foreground text-lg">Configure your BPO instance and branding.</p>
      </div>

      <Tabs defaultValue="profile" className="w-full">
        <TabsList className="grid w-full grid-cols-2 lg:grid-cols-5 mb-8 h-auto p-1 bg-muted/50 border border-border/50">
          <TabsTrigger value="profile" className="py-3 px-4 flex items-center gap-2"><Building className="h-4 w-4" /> Profile</TabsTrigger>
          <TabsTrigger value="branding" className="py-3 px-4 flex items-center gap-2"><Upload className="h-4 w-4" /> Branding</TabsTrigger>
          <TabsTrigger value="ops" className="py-3 px-4 flex items-center gap-2"><SettingsIcon className="h-4 w-4" /> Operations</TabsTrigger>
          <TabsTrigger value="hours" className="py-3 px-4 flex items-center gap-2"><Clock className="h-4 w-4" /> Hours</TabsTrigger>
          <TabsTrigger value="lang" className="py-3 px-4 flex items-center gap-2"><Globe className="h-4 w-4" /> Languages</TabsTrigger>
        </TabsList>

        <TabsContent value="profile">
          <Card className="border-border/50 shadow-lg">
            <CardHeader>
              <CardTitle>Company Profile</CardTitle>
              <CardDescription>General information about your business entity.</CardDescription>
            </CardHeader>
            <form onSubmit={handleProfileUpdate}>
              <CardContent className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div className="space-y-2">
                    <Label>Company Name</Label>
                    <Input name="company_name" defaultValue={company?.name} required />
                  </div>
                  <div className="space-y-2">
                    <Label>Company Type</Label>
                    <Select name="company_type" defaultValue="BPO">
                      <SelectTrigger><SelectValue /></SelectTrigger>
                      <SelectContent>
                        <SelectItem value="BPO">BPO</SelectItem>
                        <SelectItem value="Enterprise">Enterprise</SelectItem>
                        <SelectItem value="Agency">Agency</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                  <div className="space-y-2">
                    <Label>Business Vertical</Label>
                    <Input name="business_type" placeholder="Customer Support" required />
                  </div>
                  <div className="space-y-2">
                    <Label>Support Email</Label>
                    <Input name="support_email" type="email" placeholder="support@company.com" required />
                  </div>
                  <div className="space-y-2">
                    <Label>Timezone</Label>
                    <Input name="timezone" defaultValue="Asia/Kolkata" required />
                  </div>
                  <div className="space-y-2">
                    <Label>Country</Label>
                    <Input name="country" defaultValue="India" required />
                  </div>
                </div>
              </CardContent>
              <CardFooter className="bg-muted/30 border-t border-border/50 px-6 py-4">
                <Button type="submit" disabled={loading}>
                  {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
                  Save Changes
                </Button>
              </CardFooter>
            </form>
          </Card>
        </TabsContent>

        <TabsContent value="branding">
          <Card className="border-border/50 shadow-lg">
            <CardHeader>
              <CardTitle>Company Logo</CardTitle>
              <CardDescription>Upload your brand assets for report white-labeling.</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="flex flex-col items-center justify-center p-10 border-2 border-dashed border-border rounded-xl bg-muted/20 hover:bg-muted/30 transition-colors">
                {logoPreview ? (
                  <div className="relative group">
                    <img src={logoPreview} alt="Preview" className="h-32 w-auto object-contain rounded-lg" />
                    <Button variant="destructive" size="icon" className="absolute -top-2 -right-2 opacity-0 group-hover:opacity-100 transition-opacity" onClick={() => setLogoPreview(null)}>
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                ) : (
                  <div className="text-center">
                    <Upload className="h-10 w-10 text-muted-foreground mx-auto mb-4" />
                    <p className="text-sm font-medium">Click to upload logo</p>
                    <p className="text-xs text-muted-foreground mt-1">PNG, JPG up to 5MB</p>
                  </div>
                )}
                <Input type="file" className="hidden" id="logo-upload" accept="image/*" onChange={handleLogoUpload} disabled={loading} />
                <Label htmlFor="logo-upload" className="absolute inset-0 cursor-pointer" />
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="ops">
          <Card className="border-border/50 shadow-lg">
            <CardHeader>
              <CardTitle>Operational Limits</CardTitle>
              <CardDescription>Technical constraints for your voice pipeline.</CardDescription>
            </CardHeader>
            <form onSubmit={handleSettingsUpdate}>
              <CardContent className="space-y-6">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div className="space-y-2">
                    <Label>Concurrent Call Limit</Label>
                    <Input name="allowed_concurrent_calls" type="number" defaultValue="10" required />
                  </div>
                  <div className="space-y-2">
                    <Label>Website URL</Label>
                    <Input name="website_url" type="url" placeholder="https://example.com" />
                  </div>
                  <div className="space-y-2">
                    <Label>Industry</Label>
                    <Select name="industry_category" defaultValue="bpo">
                      <SelectTrigger><SelectValue /></SelectTrigger>
                      <SelectContent>
                        <SelectItem value="bpo">BPO & Call Center</SelectItem>
                        <SelectItem value="finance">Fintech / Banking</SelectItem>
                        <SelectItem value="healthcare">Healthcare</SelectItem>
                        <SelectItem value="tech">SaaS / Tech</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>
              </CardContent>
              <CardFooter className="bg-muted/30 border-t border-border/50 px-6 py-4">
                <Button type="submit" disabled={loading}>
                  {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
                  Update Settings
                </Button>
              </CardFooter>
            </form>
          </Card>
        </TabsContent>

        <TabsContent value="hours">
          <Card className="border-border/50 shadow-lg">
            <CardHeader>
              <CardTitle>Operating Hours</CardTitle>
              <CardDescription>Define when your AI agents are active for inbound calls.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
               <div className="rounded-lg border border-border p-4 bg-muted/20 text-sm italic text-muted-foreground">
                  Interface for adding complex slots [09:00 - 13:00, etc] is in active development.
                  Click below to save current defaults for testing.
               </div>
            </CardContent>
            <CardFooter className="bg-muted/30 border-t border-border/50 px-6 py-4">
              <Button onClick={() => {
                setWorkingHours([{
                  day_of_week: 1,
                  timezone: "Asia/Kolkata",
                  is_open: true,
                  slots: [{start_time: "09:00", end_time: "13:00"}, {start_time: "15:00", end_time: "18:00"}]
                }]);
                handleWorkingHoursUpdate();
              }} disabled={loading}>
                {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
                Save Test Configuration
              </Button>
            </CardFooter>
          </Card>
        </TabsContent>

        <TabsContent value="lang">
          <Card className="border-border/50 shadow-lg">
            <CardHeader>
              <CardTitle>Multilingual Support</CardTitle>
              <CardDescription>Select languages your AI agents are authorized to use.</CardDescription>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                {["en", "hi", "te", "es", "fr", "de"].map((lang) => (
                  <div key={lang} className="flex items-center space-x-2 p-3 border border-border rounded-lg bg-muted/10 hover:bg-muted/20 transition-colors">
                    <Checkbox id={`lang-${lang}`} checked={languages.includes(lang)} onCheckedChange={(checked) => {
                      if (checked) setLanguages([...languages, lang]);
                      else setLanguages(languages.filter(l => l !== lang));
                    }} />
                    <Label htmlFor={`lang-${lang}`} className="uppercase font-bold tracking-wider">{lang}</Label>
                  </div>
                ))}
              </div>
            </CardContent>
            <CardFooter className="bg-muted/30 border-t border-border/50 px-6 py-4">
              <Button onClick={handleLanguagesUpdate} disabled={loading || languages.length === 0}>
                {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
                Apply Language Policy
              </Button>
            </CardFooter>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}
