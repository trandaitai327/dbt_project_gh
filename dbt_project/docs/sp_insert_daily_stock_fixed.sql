USE [ReportBI]
GO
/****** Object:  StoredProcedure [dbo].[sp_Insert_tblDailyStock]    Script Date: 25/12/2025 10:52:37 ******/
SET ANSI_NULLS ON
GO
SET QUOTED_IDENTIFIER ON
GO
-- =============================================
-- Author:		@ThuyDung
-- Create date: <20/03/2025>
-- Description:	<Insert du lieu Hanh lay report cho FINDING>
-- FIXED: 2025-12-25 - Sửa công thức tính Ending (trừ StockOUT thay vì cộng)
-- =============================================
ALTER PROCEDURE [dbo].[sp_Insert_tblDailyStock]	
AS
BEGIN
	Declare @vDateTrans as varchar(8),@vDateEndding as varchar(8)
	--Set @vDateBegin = convert(varchar(8),DateAdd(day,-2,getdate()),112)
	Set @vDateTrans = convert(varchar(8),DateAdd(day,-1,getdate()),112)
	Set @vDateEndding = convert(varchar(8),getdate(),112)
	Insert into tblDailyStock(TransDate,warehouse,Location,ItemNo,BeginQty,BeginWeight,StockINQty,StockINWeight,StockOUTQty,StockOUTWeight,EndingQty,EndingWeight,OnhandQty,OnhandWeight,
	Begin24KWeight,StockIN24KWeight,StockOUT24KWeight,Onhand24KWeight,Ending24KWeight)
	Select aa.TransDate,aa.warehouse,aa.Location,aa.ItemNo,cc.BeginQty,cc.BeginWeight,convert(decimal(18,4),bb.StockINQty) as StockINQty,convert(decimal(18,4),bb.StockINWeight) as StockINWeight,convert(decimal(18,4),bb.StockOUTQty) as StockOUTQty,convert(decimal(18,4),bb.StockOUTWeight) as StockOUTWeight,
		-- ✅ FIXED: Trừ StockOUTQty thay vì cộng
		convert(decimal(18,4),(isnull(cc.BeginQty,0)+isnull(bb.StockINQty,0)-isnull(bb.StockOUTQty,0))) EndingQty,
		-- ✅ FIXED: Trừ StockOUTWeight thay vì cộng
		convert(decimal(18,4),(isnull(cc.BeginWeight,0)+isnull(bb.StockINWeight,0)-isnull(bb.StockOUTWeight,0))) as EndingWeight,
	bb.OnhandQty,bb.OnhandWeight,cc.Begin24KWeight,
	convert(decimal(18,4),bb.StockIN24KWeight) as StockIN24KWeight,
	convert(decimal(18,4),bb.StockOUT24KWeight) as StockOUT24KWeight,
	convert(decimal(18,4),bb.OnhandWeight) as Onhand24KWeight,
	-- ✅ FIXED: Trừ StockOUT24KWeight thay vì cộng
	Ending24KWeight= convert(decimal(18,4),(isnull(cc.Begin24KWeight,0)+isnull(bb.StockIN24KWeight,0)-isnull(bb.StockOUT24KWeight,0)))
	From 
	(Select distinct dd.TransDate,dd.Warehouse,dd.location,dd.ItemNo 
	From 
	(select distinct  Convert(date, DateAdd(day,-1,a.InputDate)) as TransDate ,a.warehouse,a.Location,a.ItemNo 
	from sqlReport..tblBeginStock As a inner join Production..tblItem as b on a.Facility =b.Facility and a.ItemNo =b.ItemNO 
	where a.Facility ='SIP' and Warehouse ='1031'
	And Convert(varchar(8), a.InputDate, 112) = @vDateEndding
	Union All
	select distinct Convert(date, a.TransDate) as TransDate,a.warehouse,a.Location,a.ItemNo from sqlReport..tblTransStock as a  inner join Production..tblItem as b on a.Facility =b.Facility and a.ItemNo =b.ItemNO 
	where a.Facility ='SIP' and Warehouse ='1031'
	And Convert(varchar(8), a.TransDate, 112) = @vDateTrans
	)dd)aa 
	left join
	(Select Convert(date, a.TransDate) as TransDate,  a.Warehouse,a.Location,a.ItemNo,Sum(isnull(a.StockINQty,0)) As StockINQty,Sum(isnull(a.StockINWeight,0)) As StockINWeight, Sum(isnull(a.StockOUTQty, 0)) As StockOUTQty,Sum(isnull(a.StockOUTWeight,0)) As StockOUTWeight, 
	b.OnhandQty as OnhandQty, b.OnhandWeight as OnhandWeight,Sum(isnull((a.StockINWeight*a.YearGold)/99.99,0)) As StockIN24KWeight,
	Sum(isnull((a.StockOUTWeight*a.YearGold)/99.99,0)) As StockOUT24KWeight,
	(b.OnhandWeight * Max(a.YearGold)) as Onhand24KWeight  
	From sqlReport..tblTransStock  As a left join Production..MITLOC As b  On a.facility =b.facility And a.warehouse =b.warehouse And a.Location =b.Location And a.ItemNo =b.ItemNo    
	Where a.Facility ='SIP' and a.Warehouse ='1031'
	And Convert(date, a.TransDate) = @vDateTrans
	Group by Convert(date, a.TransDate),a.ItemNo,a.Warehouse,a.Location,b.OnhandQty , b.OnhandWeight )bb on aa.TransDate = bb.TransDate And aa.warehouse =bb.warehouse and aa.Location =bb.location  And aa.ItemNo =bb.ItemNo  
	left join 
	(select   Convert(date, DateAdd(day,-1,a.InputDate)) as TransDate,a.Warehouse,a.Location,ItemNo,a.OnhandQty as BeginQty ,a.OnhandWeight as BeginWeight, (a.OnhandWeight*a.YearGold/99.99) as Begin24KWeight 
	from sqlReport..tblBeginStock As a  
	where a.Facility ='SIP' and a.Warehouse ='1031' 
	And Convert(varchar(8), a.InputDate, 112) = @vDateEndding )cc on aa.TransDate =cc.TransDate And aa.warehouse =cc.warehouse and aa.Location =cc.location  And aa.itemNo = cc.ItemNo
	
END

