import { Handle, Position, type NodeProps } from '@xyflow/react';

import { type HostNode } from './types';

export function BTNode({
  data,
}: NodeProps<BTNode>) {

  return (
    // We add this class to use the same styles as React Flow's default nodes.
    <div className="BTNodes">
      <div><p><u>ID:</u> {data.label[0]}</p></div>
      <div><p><u>MAC:</u> {data.label[1]}</p></div>
      <div><p><u>COMPANY:</u> {data.label[2]}</p></div>
      <div><p><u>LOCALNAME:</u> {data.label[3]}</p></div>
      <div><p><u>VENDOR:</u> {data.label[4]}</p></div>
      <div><p><u>RSSI:</u> {data.label[5]!=0 ? data.label[5] : "--"} dBm</p></div>
      <div><p><u>LAST AD:</u> {(new Date(data.label[6] * 1000)).toLocaleString()}</p></div>
      <div><p><u>FIRST AD:</u> {(new Date(data.label[7] * 1000)).toLocaleString()}</p></div>
      <Handle type="source" position={Position.Bottom} />
    </div>
  );
}
