`timescale 1ns/1ps
module wire_reference_tb;
 reg clk=0;
 reg rst_n=0;
 wire rstn_out, init_over, scl;
 tri1 sda;
 integer bytes=0, transactions=0, bitpos=0;
 reg active=0;
 reg [7:0] shift=0;
 always #50 clk=~clk;
 ms72xx_ctl dut(.clk(clk),.rst_n(rst_n),.rstn_out(rstn_out),.init_over(init_over),.iic_scl(scl),.iic_sda(sda));
 // ACK each released write-byte ninth clock; no register semantics are modeled.
 assign sda = (dut.u_i2c_dri.sda_dir === 1'b0) ? 1'b0 : 1'bz;
 always @(negedge sda) if(scl === 1'b1) begin
   if(active) $fatal(1,"Unexpected repeated start in write sequence");
   active=1; bitpos=0; bytes=0; shift=0;
 end
 always @(posedge scl) if(active) begin
   if(bitpos<8) begin
     if(sda !== 1'b0 && sda !== 1'b1) $fatal(1,"Unknown SDA");
     shift={shift[6:0],sda}; bitpos=bitpos+1;
   end else begin
     if(sda !== 1'b0) $fatal(1,"Expected modeled ACK");
     $display("BYTE %0d %0d %02x",transactions,bytes,shift);
     bytes=bytes+1;bitpos=0;shift=0;
   end
 end
 always @(posedge sda) if(scl === 1'b1 && active) begin
   if(bytes!=4) $fatal(1,"Write must contain address plus 3 data bytes; got %0d",bytes);
   // STOP's final SCL edge begins an unused partial byte; discard it.
   active=0;transactions=transactions+1;
 end
 initial begin
   // The reference reset counter has synchronous reset on a clock gated off by reset.
   // Model its FPGA power-up zero explicitly; no bus FSM/address path is modified.
   dut.u_i2c_ms7210_cfg.rstn_1ms=0;
   #500 rst_n=1;
   wait(init_over===1'b1);
   #5000;
   if(transactions!=50 || active) $fatal(1,"Expected 50 complete writes, got %0d",transactions);
   $display("COMPLETE 50");$finish;
 end
 initial begin #30000000; $fatal(1,"Reference initialization timed out"); end
endmodule
