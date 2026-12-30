import { Handle, Position, type NodeProps } from '@xyflow/react';

import { type APNode } from './types';

export function APNode({
  data,
}: NodeProps<APNode>) {
  return (
    // We add this class to use the same styles as React Flow's default nodes.
    <div className="regNodes">
      <div><p><u>ID:</u> {data.label[0]}</p></div>
      <div><p><u>SSID:</u> {data.label[1]}</p></div>
      <div><p><u>BSSID:</u> {data.label[2]}</p></div>
      <div><p><u>VENDOR:</u> {data.label[3]}</p></div>
      <div><p><u>RSSI:</u> {data.label[6]!=0 ? data.label[6] : "--"} dBm</p></div>
      <div><p><u>TOTAL PROBE COUNT:</u> {data.label[5]}</p></div>
      <div><p><u>HOSTS:</u> {data.label[4]}</p></div>
      <div><p><u>COMMENT:</u> {data.label[9]}</p></div>
      <div><p><u>FIRST BEACON:</u> {(new Date(data.label[8] * 1000)).toLocaleString()}</p></div>
      <div><p><u>LAST BEACON:</u> {(new Date(data.label[7] * 1000)).toLocaleString()}</p></div>
      <Handle type="source" position={Position.Bottom} />
    </div>
  );
}
