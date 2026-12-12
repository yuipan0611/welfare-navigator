// API B、C：主題清單與主題福利清單
import type { Topic, TopicId, TopicsResponse, TopicWelfaresResponse } from '../types/api'
import { getJson } from './http'

export async function fetchTopics(): Promise<Topic[]> {
  const data = await getJson<TopicsResponse>('/api/topics')
  return data.items
}

export function fetchTopicWelfares(topicId: TopicId): Promise<TopicWelfaresResponse> {
  return getJson<TopicWelfaresResponse>(`/api/topics/${topicId}/welfares`)
}
