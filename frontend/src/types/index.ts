export type User = { id: number; full_name: string; email: string; location: string | null; created_at: string }
export type AuthResponse = { access_token: string; token_type: string; user: User }
export type Source = { title: string; url: string }
export type Advisory = { disease_explanation: string; prevention_recommendations: string[]; treatment_guidance: string[]; knowledge_sources: Source[] }
export type Task = { id: number; task_name: string; task_description: string; scheduled_date: string; status: 'pending' | 'completed'; priority: 'low' | 'medium' | 'high'; cadence: 'daily' | 'weekly' | 'monthly' }
export type Plan = { id: number; analysis_id: number; plan_title: string; plan_description: string; start_date: string; end_date: string; tasks: Task[] }
export type AgentLog = { agent_name: string; execution_status: string; execution_time: number; error_message: string | null }
export type Analysis = { id: number; crop_name: string; image_url: string; growth_stage: string; location: string | null; notes: string | null; predicted_disease: string | null; confidence_score: number | null; symptoms: string[]; analysis_status: string; uncertainty: string | null; image_suitable: boolean | null; created_at: string; advisory: Advisory | null; plan: Plan | null; logs: AgentLog[] }

