import React from 'react'
import {SceneChain, type ChainScene} from '../ae-primitives/transisi/SceneChain'

export type Scene = {
  frames: number
  archetype: string
  text?: string
  enter?: 'cut' | 'grid' | 'flash' | 'whip'
  [key: string]: unknown
}
export type Timeline = {
  fps: number
  width: number
  height: number
  order: string[]
  scenes: Record<string, Scene>
}
export type Registry = Record<string, React.ComponentType<{scene: Scene}>>

export function Sequencer({timeline, registry}: {timeline: Timeline; registry: Registry}) {
  const scenes: ChainScene[] = timeline.order.map(id => {
    const View = registry[id]
    const scene = timeline.scenes[id]
    if (!View || !scene) throw Error('Missing scene: ' + id)
    return {id, durationInFrames: scene.frames, enter: {type: scene.enter ?? 'cut'},
      content: <View scene={scene}/>}
  })
  return <SceneChain scenes={scenes}/>
}
