import { Handle, Position, type NodeProps } from '@xyflow/react';

import { type HostNode } from './types';

export function HostNode({
  data,
}: NodeProps<HostNode>) {

  return (
    // We add this class to use the same styles as React Flow's default nodes.
    <div className="regNodes">
      <div><p><u>ID:</u> {data.label[0]}</p></div>
      <div><p><u>Alias:</u> {data.label[8]}</p></div>
      <div><p><u>MAC:</u> {data.label[1]}</p></div>
      <div><p><u>Vendor:</u> {data.label[2]}</p></div>
      <div><p><u>RSSI:</u> {data.label[3]!=0 ? data.label[3] : "--"} dBm</p></div>
      <div><p><u>AP PROBE COUNT:</u> {data.label[5]}</p></div>
      <div><p><u>TOTAL PROBE COUNT:</u> {data.label[4]}</p></div>
      <div><p><u>FIRST PROBE:</u> {(new Date(data.label[7] * 1000)).toLocaleString()}</p></div>
      <div><p><u>LAST PROBE:</u> {(new Date(data.label[6] * 1000)).toLocaleString()}</p></div>
      <Handle type="source" position={Position.Bottom} />
    </div>
  );
}
