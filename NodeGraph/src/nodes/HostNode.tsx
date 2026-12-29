import { Handle, Position, type NodeProps } from '@xyflow/react';

import { type HostNode } from './types';

export function HostNode({
  data,
}: NodeProps<HostNode>) {

  return (
    // We add this class to use the same styles as React Flow's default nodes.
    <div className="regNodes">
      <div><strong>ID:</strong> {data.label[0]}</div>
      <div><b>Alias:</b> {data.label[6]}</div>
      <div><b>MAC:</b> {data.label[1]}</div>
      <div><b>Vendor:</b> {data.label[2]}</div>
      <div><b>RSSI:</b> {data.label[3]!=0 ? data.label[3] : "--"} dBm</div>
      <div><b>AP PROBE COUNT:</b> {data.label[5]}</div>
      <div><b>TOTAL PROBE COUNT:</b> {data.label[4]}</div>
      <div><b>LAST PROBE:</b> {(new Date(data.label[7] * 1000)).toString()}</div>
      <div><b>FIRST PROBE:</b> {(new Date(data.label[8] * 1000)).toString()}</div>
      <Handle type="source" position={Position.Bottom} />
    </div>
  );
}
