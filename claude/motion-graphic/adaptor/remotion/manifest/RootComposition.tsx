import React from 'react'
import {Composition} from 'remotion'
import {Sequencer, type Registry, type Timeline} from './foundation/Sequencer'
import {registry as modules} from './registry'
import data from './timeline'

const timeline = data as Timeline
const registry: Registry = modules
const RootVideo = () => <Sequencer timeline={timeline} registry={registry}/>
const {width, height, fps, order, scenes} = timeline
const canvas = {width, height, fps}
export const RootComposition = () => <>
  <Composition {...canvas} id="Utama" component={RootVideo}
    durationInFrames={order.reduce((n,id) => n + scenes[id].frames, 0)}/>
  {order.map(id => {
    const View = registry[id]
    const Solo = () => <View scene={scenes[id]}/>
    return <Composition {...canvas} key={id} id={id.replace(/_/g,'-')}
      component={Solo} durationInFrames={scenes[id].frames}/>
  })}
</>
