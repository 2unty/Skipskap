import { Handle, Position, type NodeProps } from '@xyflow/react';

import { type HostNode } from './types';

export function HostNode({
  data,
}: NodeProps<HostNode>) {

  return (
    // We add this class to use the same styles as React Flow's default nodes.
    <div className="regNodes">
      <div><u>ID:</u> {data.label[0]}</div>
      <div><u>Alias:</u> {data.label[6]}</div>
      <div><u>MAC:</u> {data.label[1]}</div>
      <div><u>Vendor:</u> {data.label[2]}</div>
      <div><u>RSSI:</u> {data.label[3]!=0 ? data.label[3] : "--"} dBm</div>
      <div><u>AP PROBE COUNT:</u> {data.label[5]}</div>
      <div><u>TOTAL PROBE COUNT:</u> {data.label[4]}</div>
      <div><u>LAST PROBE:</u> {(new Date(data.label[7] * 1000)).toLocaleString()}</div>
      <div><u>FIRST PROBE:</u> {(new Date(data.label[8] * 1000)).toLocaleString()}</div>
      <Handle type="source" position={Position.Bottom} />
    </div>
  );
}
