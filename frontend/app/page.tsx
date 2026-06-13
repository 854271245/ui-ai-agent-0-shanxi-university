"use client";

import dynamic from "next/dynamic";
import { FormEvent, useEffect, useMemo, useState } from "react";
import {
  BarChart3,
  Bell,
  Bike,
  Bot,
  CalendarDays,
  CloudSun,
  DoorOpen,
  Heart,
  MapPinned,
  Navigation,
  Newspaper,
  Package,
  Search,
  Send,
  ShoppingBag,
  Sparkles,
  Star,
  Utensils,
} from "lucide-react";

import { api, API_BASE, Building, CanteenItem, Classroom, ExpressStation, RoutePlan } from "@/lib/api";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { cn } from "@/lib/utils";

const ReactECharts = dynamic(() => import("echarts-for-react"), { ssr: false });

type Announcement = { title: string; date: string; url: string; source: string };
type Weather = { city: string; temperature: number; wind_speed: number; summary: string; source: string };
type CalendarItem = { date: string; title: string; type: string };
type MarketplaceItem = {
  id: number;
  title: string;
  category: string;
  price: number;
  seller: string;
  description: string;
  favorite_count: number;
  status: string;
};
type Errand = {
  id: number;
  title: string;
  type: string;
  reward: number;
  pickup: string;
  dropoff: string;
  status: string;
};
type Analytics = {
  canteen_heat: { name: string; value: number }[];
  classroom_heat: { name: string; value: number }[];
  building_visits: { name: string; value: number }[];
  user_activity: { name: string; value: number }[];
};

const typeLabels: Record<string, string> = {
  academic: "教学",
  classroom: "教室",
  dining: "食堂",
  dorm: "宿舍",
  express: "快递",
  sport: "运动",
  service: "服务",
  transport: "交通",
  plaza: "广场",
  study: "自习",
  gate: "校门",
};

const categories = ["全部", "教学", "教室", "食堂", "宿舍", "快递", "运动", "服务"];
const categoryToType: Record<string, string | null> = {
  全部: null,
  教学: "academic",
  教室: "classroom",
  食堂: "dining",
  宿舍: "dorm",
  快递: "express",
  运动: "sport",
  服务: "service",
};

function position(point: { lat: number; lng: number }, bounds: { minLat: number; maxLat: number; minLng: number; maxLng: number }) {
  const x = ((point.lng - bounds.minLng) / Math.max(bounds.maxLng - bounds.minLng, 0.0001)) * 100;
  const y = ((bounds.maxLat - point.lat) / Math.max(bounds.maxLat - bounds.minLat, 0.0001)) * 100;
  return { left: `${Math.min(96, Math.max(4, x))}%`, top: `${Math.min(92, Math.max(6, y))}%` };
}

function CampusMap({
  buildings,
  route,
  selected,
  setSelected,
}: {
  buildings: Building[];
  route: RoutePlan | null;
  selected: Building | null;
  setSelected: (building: Building) => void;
}) {
  const bounds = useMemo(() => {
    const lats = buildings.map((item) => item.lat);
    const lngs = buildings.map((item) => item.lng);
    return {
      minLat: Math.min(...lats),
      maxLat: Math.max(...lats),
      minLng: Math.min(...lngs),
      maxLng: Math.max(...lngs),
    };
  }, [buildings]);

  const polyline = useMemo(() => {
    if (!route) return "";
    return route.path
      .map((point) => {
        const pos = position(point, bounds);
        return `${parseFloat(pos.left)} ${parseFloat(pos.top)}`;
      })
      .join(" ");
  }, [route, bounds]);

  return (
    <div className="relative min-h-[520px] overflow-hidden rounded-lg border bg-[#eef5ef] map-grid">
      <div className="absolute inset-x-8 top-1/2 h-14 -translate-y-1/2 rounded-full bg-[#cfe1d4]" />
      <div className="absolute left-1/2 top-10 h-[82%] w-14 -translate-x-1/2 rounded-full bg-[#dde5d3]" />
      <div className="absolute bottom-10 left-8 right-8 h-10 rounded-full bg-[#d9e6ea]" />
      <svg viewBox="0 0 100 100" className="pointer-events-none absolute inset-0 h-full w-full" preserveAspectRatio="none">
        {route ? <polyline points={polyline} fill="none" stroke="#e67e22" strokeWidth="1.4" strokeLinecap="round" strokeDasharray="3 2" /> : null}
      </svg>
      {buildings.map((building) => {
        const pos = position(building, bounds);
        const active = selected?.id === building.id || route?.origin.id === building.id || route?.destination.id === building.id;
        return (
          <button
            key={building.id}
            type="button"
            title={building.name}
            onClick={() => setSelected(building)}
            className={cn(
              "absolute z-10 flex h-8 w-8 -translate-x-1/2 -translate-y-1/2 items-center justify-center rounded-full border-2 bg-white text-[11px] font-bold shadow transition hover:scale-110",
              active ? "border-accent text-accent" : "border-primary/40 text-primary",
            )}
            style={pos}
          >
            {building.type === "dining" ? "食" : building.type === "dorm" ? "宿" : building.type === "express" ? "快" : "点"}
          </button>
        );
      })}
      <div className="absolute bottom-4 left-4 max-w-[320px] rounded-lg border bg-white/92 p-3 shadow-soft">
        <p className="text-sm font-semibold">{selected?.name || "选择一个校园点位"}</p>
        <p className="mt-1 line-clamp-3 text-xs leading-5 text-muted-foreground">
          {selected?.description || "点击地图上的点位，查看建筑、宿舍、食堂、快递站或教室详情。"}
        </p>
      </div>
    </div>
  );
}

function SectionTitle({ icon: Icon, title, action }: { icon: typeof MapPinned; title: string; action?: React.ReactNode }) {
  return (
    <div className="mb-3 flex items-center justify-between gap-3">
      <div className="flex items-center gap-2">
        <span className="flex h-8 w-8 items-center justify-center rounded-md bg-secondary text-primary">
          <Icon className="h-4 w-4" />
        </span>
        <h2 className="text-lg font-semibold">{title}</h2>
      </div>
      {action}
    </div>
  );
}

export default function Home() {
  const [buildings, setBuildings] = useState<Building[]>([]);
  const [category, setCategory] = useState("全部");
  const [query, setQuery] = useState("");
  const [selected, setSelected] = useState<Building | null>(null);
  const [fromId, setFromId] = useState("");
  const [toId, setToId] = useState("");
  const [route, setRoute] = useState<RoutePlan | null>(null);
  const [weather, setWeather] = useState<Weather | null>(null);
  const [announcements, setAnnouncements] = useState<Announcement[]>([]);
  const [news, setNews] = useState<Announcement[]>([]);
  const [calendar, setCalendar] = useState<CalendarItem[]>([]);
  const [canteens, setCanteens] = useState<CanteenItem[]>([]);
  const [canteenMode, setCanteenMode] = useState("recommended");
  const [classrooms, setClassrooms] = useState<Classroom[]>([]);
  const [expressStations, setExpressStations] = useState<ExpressStation[]>([]);
  const [marketplace, setMarketplace] = useState<MarketplaceItem[]>([]);
  const [errands, setErrands] = useState<Errand[]>([]);
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [chatInput, setChatInput] = useState("新生到校后先办什么？");
  const [chatAnswer, setChatAnswer] = useState("DongshanGPT 已就绪。");
  const [loading, setLoading] = useState(false);

  const filteredBuildings = useMemo(() => {
    const selectedType = categoryToType[category];
    return buildings.filter((item) => {
      const categoryMatch = !selectedType || item.type === selectedType;
      const queryMatch = !query || `${item.name}${item.description}`.toLowerCase().includes(query.toLowerCase());
      return categoryMatch && queryMatch;
    });
  }, [buildings, category, query]);

  useEffect(() => {
    async function load() {
      const [buildingRows, weatherRow, announcementRows, newsRows, calendarRows, classroomRows, expressRows, marketRows, errandRows, analyticsRow] =
        await Promise.all([
          api<Building[]>("/api/buildings"),
          api<Weather>("/api/life/weather"),
          api<Announcement[]>("/api/life/announcements"),
          api<Announcement[]>("/api/life/news"),
          api<CalendarItem[]>("/api/life/calendar"),
          api<Classroom[]>("/api/classrooms?status=free"),
          api<ExpressStation[]>("/api/express/stations"),
          api<MarketplaceItem[]>("/api/marketplace/items"),
          api<Errand[]>("/api/errands"),
          api<Analytics>("/api/analytics/overview"),
        ]);
      setBuildings(buildingRows);
      setSelected(buildingRows[0] || null);
      setFromId(buildingRows[0]?.id || "");
      setToId(buildingRows[4]?.id || "");
      setWeather(weatherRow);
      setAnnouncements(announcementRows);
      setNews(newsRows);
      setCalendar(calendarRows);
      setClassrooms(classroomRows);
      setExpressStations(expressRows);
      setMarketplace(marketRows);
      setErrands(errandRows);
      setAnalytics(analyticsRow);
    }
    load().catch((error) => setChatAnswer(`后端连接失败：${error.message}。请确认 ${API_BASE} 已启动。`));
  }, []);

  useEffect(() => {
    api<CanteenItem[]>(`/api/canteens/recommendations?mode=${canteenMode}`)
      .then(setCanteens)
      .catch(() => setCanteens([]));
  }, [canteenMode]);

  async function planRoute() {
    if (!fromId || !toId) return;
    const nextRoute = await api<RoutePlan>(`/api/map/route?from_id=${fromId}&to_id=${toId}`);
    setRoute(nextRoute);
    setSelected(nextRoute.destination);
  }

  async function askDongshanGPT(event: FormEvent) {
    event.preventDefault();
    if (!chatInput.trim()) return;
    setLoading(true);
    try {
      const response = await api<{ answer: string; sources: string[]; provider: string }>("/api/ai/chat", {
        method: "POST",
        body: JSON.stringify({ message: chatInput, history: [] }),
      });
      setChatAnswer(`${response.answer}\n\n来源：${response.sources.join("，")}｜${response.provider}`);
    } finally {
      setLoading(false);
    }
  }

  async function createMarketplace(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await api<MarketplaceItem>("/api/marketplace/items", {
      method: "POST",
      body: JSON.stringify({
        title: String(form.get("title")),
        category: String(form.get("category")),
        price: Number(form.get("price")),
        seller: String(form.get("seller")),
        description: String(form.get("description")),
      }),
    });
    event.currentTarget.reset();
    setMarketplace(await api<MarketplaceItem[]>("/api/marketplace/items"));
  }

  async function createErrand(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    await api<Errand>("/api/errands", {
      method: "POST",
      body: JSON.stringify({
        title: String(form.get("title")),
        type: String(form.get("type")),
        reward: Number(form.get("reward")),
        pickup: String(form.get("pickup")),
        dropoff: String(form.get("dropoff")),
      }),
    });
    event.currentTarget.reset();
    setErrands(await api<Errand[]>("/api/errands"));
  }

  const barOption = (title: string, data: { name: string; value: number }[]) => ({
    title: { text: title, left: 0, top: 0, textStyle: { fontSize: 13, color: "#233447" } },
    grid: { top: 36, right: 12, bottom: 28, left: 42 },
    xAxis: { type: "category", data: data.map((item) => item.name), axisLabel: { fontSize: 10, interval: 0 } },
    yAxis: { type: "value", splitLine: { lineStyle: { color: "#e5e7eb" } } },
    series: [{ type: "bar", data: data.map((item) => item.value), itemStyle: { color: "#128b7c", borderRadius: [4, 4, 0, 0] } }],
    tooltip: {},
  });

  return (
    <main className="min-h-screen">
      <div className="container py-5">
        <header className="mb-5 flex flex-col gap-4 border-b pb-4 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <div className="flex flex-wrap items-center gap-2">
              <Badge className="border-primary/30 bg-white text-primary">Dongshan Life OS</Badge>
              <Badge className="bg-[#fff5e8] text-[#9a4f0e]">MVP 可运行版</Badge>
            </div>
            <h1 className="mt-3 text-3xl font-bold tracking-normal text-[#18343c] md:text-4xl">Shanxi University Dongshan Life OS</h1>
            <p className="mt-2 max-w-3xl text-sm leading-6 text-muted-foreground">
              山西大学东山校区智慧生活平台，覆盖地图、生活服务、学习空间、交易跑腿、AI 问答与管理分析。
            </p>
          </div>
          <div className="grid grid-cols-3 gap-2 text-center text-xs text-muted-foreground">
            <div className="rounded-lg border bg-white p-3">
              <p className="text-lg font-bold text-primary">{buildings.length}</p>
              <p>校园点位</p>
            </div>
            <div className="rounded-lg border bg-white p-3">
              <p className="text-lg font-bold text-primary">{classrooms.length}</p>
              <p>空教室</p>
            </div>
            <div className="rounded-lg border bg-white p-3">
              <p className="text-lg font-bold text-primary">{marketplace.length + errands.length}</p>
              <p>生活订单</p>
            </div>
          </div>
        </header>

        <section className="grid gap-4 xl:grid-cols-[1.55fr_0.95fr]">
          <Card>
            <CardHeader className="pb-3">
              <SectionTitle
                icon={MapPinned}
                title="校园地图"
                action={
                  <div className="flex items-center gap-2">
                    <Search className="h-4 w-4 text-muted-foreground" />
                    <Input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="搜索建筑、教室、食堂" className="w-44" />
                  </div>
                }
              />
              <div className="flex flex-wrap gap-2">
                {categories.map((item) => (
                  <Button key={item} type="button" size="sm" variant={category === item ? "default" : "outline"} onClick={() => setCategory(item)}>
                    {item}
                  </Button>
                ))}
              </div>
            </CardHeader>
            <CardContent>
              <CampusMap buildings={filteredBuildings.length ? filteredBuildings : buildings} route={route} selected={selected} setSelected={setSelected} />
              <div className="mt-4 grid gap-3 lg:grid-cols-[1fr_1fr_auto]">
                <select className="h-9 rounded-md border bg-white px-3 text-sm" value={fromId} onChange={(event) => setFromId(event.target.value)}>
                  {buildings.map((building) => (
                    <option key={building.id} value={building.id}>
                      从 {building.name}
                    </option>
                  ))}
                </select>
                <select className="h-9 rounded-md border bg-white px-3 text-sm" value={toId} onChange={(event) => setToId(event.target.value)}>
                  {buildings.map((building) => (
                    <option key={building.id} value={building.id}>
                      到 {building.name}
                    </option>
                  ))}
                </select>
                <Button onClick={planRoute}>
                  <Navigation className="h-4 w-4" />
                  路线规划
                </Button>
              </div>
              {route ? (
                <div className="mt-3 rounded-lg border bg-white p-3 text-sm">
                  <p className="font-medium">
                    {route.origin.name} 到 {route.destination.name}: {route.distance_meters} 米，约 {route.eta_minutes} 分钟
                  </p>
                  <div className="mt-2 flex flex-wrap gap-2">
                    {route.steps.map((step) => (
                      <Badge key={step}>{step}</Badge>
                    ))}
                  </div>
                </div>
              ) : null}
            </CardContent>
          </Card>

          <div className="grid gap-4">
            <Card>
              <CardHeader>
                <SectionTitle icon={Bot} title="DongshanGPT" />
              </CardHeader>
              <CardContent>
                <form onSubmit={askDongshanGPT} className="flex gap-2">
                  <Input value={chatInput} onChange={(event) => setChatInput(event.target.value)} placeholder="问校园导航、新生报到、考研规划" />
                  <Button type="submit" size="icon" disabled={loading} title="发送">
                    <Send className="h-4 w-4" />
                  </Button>
                </form>
                <div className="mt-3 min-h-40 whitespace-pre-wrap rounded-lg border bg-muted/50 p-3 text-sm leading-6">{chatAnswer}</div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <SectionTitle icon={CloudSun} title="校园生活助手" />
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="grid grid-cols-2 gap-3">
                  <div className="rounded-lg border bg-white p-3">
                    <p className="text-xs text-muted-foreground">{weather?.city || "太原"}天气</p>
                    <p className="mt-1 text-2xl font-bold text-primary">{weather ? `${weather.temperature}℃` : "--"}</p>
                    <p className="text-xs text-muted-foreground">{weather?.summary}</p>
                  </div>
                  <a href="/dongshan_survival_guide.pdf" className="rounded-lg border bg-white p-3 transition hover:border-primary">
                    <p className="text-xs text-muted-foreground">新生生存指南</p>
                    <p className="mt-1 flex items-center gap-2 text-sm font-semibold text-primary">
                      <Sparkles className="h-4 w-4" />
                      PDF 手册
                    </p>
                    <p className="mt-1 text-xs text-muted-foreground">报到、宿舍、校园卡、网络办理</p>
                  </a>
                </div>
                <div className="space-y-2">
                  {[...announcements.slice(0, 2), ...news.slice(0, 2)].map((item) => (
                    <a key={item.title} href={item.url} target="_blank" className="flex items-start gap-2 rounded-md border bg-white p-2 text-sm hover:border-primary">
                      {item.source === "sxu.edu.cn" ? <Newspaper className="mt-0.5 h-4 w-4 text-primary" /> : <Bell className="mt-0.5 h-4 w-4 text-accent" />}
                      <span className="line-clamp-2 flex-1">{item.title}</span>
                      <span className="text-xs text-muted-foreground">{item.date}</span>
                    </a>
                  ))}
                </div>
                <div className="grid gap-2 md:grid-cols-2">
                  {calendar.map((item) => (
                    <div key={item.date} className="rounded-md border bg-white p-2 text-sm">
                      <p className="flex items-center gap-2 font-medium">
                        <CalendarDays className="h-4 w-4 text-primary" />
                        {item.date}
                      </p>
                      <p className="mt-1 text-muted-foreground">{item.title}</p>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>
        </section>

        <section className="mt-4 grid gap-4 xl:grid-cols-3">
          <Card>
            <CardHeader>
              <SectionTitle icon={Utensils} title="食堂推荐系统" />
              <div className="flex flex-wrap gap-2">
                {[
                  ["recommended", "推荐菜"],
                  ["value", "性价比"],
                  ["diet", "减脂餐"],
                  ["night", "夜宵"],
                ].map(([value, label]) => (
                  <Button key={value} size="sm" variant={canteenMode === value ? "default" : "outline"} onClick={() => setCanteenMode(value)}>
                    {label}
                  </Button>
                ))}
              </div>
            </CardHeader>
            <CardContent className="space-y-2">
              {canteens.map((item) => (
                <div key={item.id} className="rounded-lg border bg-white p-3">
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <p className="font-semibold">{item.dish}</p>
                      <p className="text-xs text-muted-foreground">
                        {item.canteen} {item.floor}F / {item.window}
                      </p>
                    </div>
                    <p className="text-sm font-bold text-primary">¥{item.price}</p>
                  </div>
                  <div className="mt-2 flex flex-wrap gap-2">
                    <Badge className="text-[#9a4f0e]">
                      <Star className="mr-1 h-3 w-3" />
                      {item.rating}
                    </Badge>
                    {item.tags.map((tag) => (
                      <Badge key={tag}>{tag}</Badge>
                    ))}
                  </div>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <SectionTitle icon={DoorOpen} title="空教室系统" />
            </CardHeader>
            <CardContent className="space-y-2">
              {classrooms.slice(0, 9).map((item) => (
                <div key={item.id} className="flex items-center justify-between gap-3 rounded-lg border bg-white p-3">
                  <div>
                    <p className="font-semibold">
                      {item.building} {item.room}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      {item.capacity}座 / {item.features.join("、")}
                    </p>
                  </div>
                  <Badge className="bg-[#ecfdf3] text-primary">
                    <Heart className="mr-1 h-3 w-3" />
                    {item.favorite_count}
                  </Badge>
                </div>
              ))}
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <SectionTitle icon={Package} title="快递助手" />
            </CardHeader>
            <CardContent className="space-y-2">
              {expressStations.map((item) => (
                <div key={item.id} className="rounded-lg border bg-white p-3">
                  <div className="flex items-start justify-between">
                    <p className="font-semibold">{item.name}</p>
                    <Badge>{item.provider}</Badge>
                  </div>
                  <p className="mt-1 text-sm text-muted-foreground">{item.location}</p>
                  <p className="mt-2 text-xs text-muted-foreground">
                    {item.opening_hours} / 提前 {item.reminder_minutes} 分钟提醒
                  </p>
                </div>
              ))}
            </CardContent>
          </Card>
        </section>

        <section className="mt-4 grid gap-4 xl:grid-cols-2">
          <Card>
            <CardHeader>
              <SectionTitle icon={ShoppingBag} title="二手交易市场" />
            </CardHeader>
            <CardContent>
              <form onSubmit={createMarketplace} className="mb-3 grid gap-2 md:grid-cols-5">
                <Input name="title" placeholder="商品" required />
                <select name="category" className="h-9 rounded-md border bg-white px-2 text-sm">
                  <option>教材</option>
                  <option>考研资料</option>
                  <option>数码产品</option>
                  <option>自行车</option>
                </select>
                <Input name="price" type="number" min="0" placeholder="价格" required />
                <Input name="seller" placeholder="卖家" required />
                <Input name="description" placeholder="描述" required />
                <Button className="md:col-span-5" type="submit">
                  发布商品
                </Button>
              </form>
              <div className="grid gap-2 md:grid-cols-2">
                {marketplace.map((item) => (
                  <div key={item.id} className="rounded-lg border bg-white p-3">
                    <div className="flex justify-between gap-2">
                      <p className="font-semibold">{item.title}</p>
                      <p className="font-bold text-primary">¥{item.price}</p>
                    </div>
                    <p className="mt-1 text-xs text-muted-foreground">{item.description}</p>
                    <div className="mt-2 flex gap-2">
                      <Badge>{item.category}</Badge>
                      <Badge>{item.seller}</Badge>
                      <Badge>
                        <Heart className="mr-1 h-3 w-3" />
                        {item.favorite_count}
                      </Badge>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <SectionTitle icon={Bike} title="校园跑腿平台" />
            </CardHeader>
            <CardContent>
              <form onSubmit={createErrand} className="mb-3 grid gap-2 md:grid-cols-5">
                <Input name="title" placeholder="任务" required />
                <select name="type" className="h-9 rounded-md border bg-white px-2 text-sm">
                  <option>代取快递</option>
                  <option>代买饭</option>
                  <option>校园拼车</option>
                  <option>校园兼职</option>
                </select>
                <Input name="reward" type="number" min="0" placeholder="赏金" required />
                <Input name="pickup" placeholder="取/起点" required />
                <Input name="dropoff" placeholder="送/终点" required />
                <Button className="md:col-span-5" type="submit">
                  发布任务
                </Button>
              </form>
              <div className="space-y-2">
                {errands.map((item) => (
                  <div key={item.id} className="rounded-lg border bg-white p-3">
                    <div className="flex justify-between gap-2">
                      <p className="font-semibold">{item.title}</p>
                      <p className="font-bold text-primary">¥{item.reward}</p>
                    </div>
                    <p className="mt-1 text-xs text-muted-foreground">
                      {item.pickup} → {item.dropoff}
                    </p>
                    <div className="mt-2 flex gap-2">
                      <Badge>{item.type}</Badge>
                      <Badge>{item.status}</Badge>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </section>

        <section className="mt-4">
          <Card>
            <CardHeader>
              <SectionTitle icon={BarChart3} title="管理分析 Dashboard" />
            </CardHeader>
            <CardContent>
              {analytics ? (
                <div className="grid gap-4 xl:grid-cols-4">
                  <ReactECharts option={barOption("食堂热度", analytics.canteen_heat)} style={{ height: 260 }} />
                  <ReactECharts option={barOption("自习室热度", analytics.classroom_heat)} style={{ height: 260 }} />
                  <ReactECharts option={barOption("建筑访问量", analytics.building_visits)} style={{ height: 260 }} />
                  <ReactECharts option={barOption("用户活跃", analytics.user_activity)} style={{ height: 260 }} />
                </div>
              ) : (
                <p className="text-sm text-muted-foreground">数据加载中...</p>
              )}
            </CardContent>
          </Card>
        </section>
      </div>
    </main>
  );
}
